import { readFile, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "../../..", "..");
const openApiPath = resolve(root, "docs/api/openapi.json");
const outputPath = resolve(root, "packages/typescript/api-client/src/generated.ts");

function pascalCase(value) {
  return value
    .replace(/[^a-zA-Z0-9]+/g, " ")
    .trim()
    .split(/\s+/)
    .map((part) => `${part.slice(0, 1).toUpperCase()}${part.slice(1)}`)
    .join("");
}

function operationFunctionName(operationId) {
  return operationId.replace(/_([a-z])/g, (_match, letter) => letter.toUpperCase());
}

function refName(ref) {
  const prefix = "#/components/schemas/";
  if (!ref.startsWith(prefix)) {
    throw new Error(`unsupported schema ref: ${ref}`);
  }
  return ref.slice(prefix.length);
}

function schemaType(schema, components) {
  if (schema === true) {
    return "unknown";
  }
  if (Object.keys(schema).length === 1 && schema.title) {
    return "unknown";
  }
  if (schema.$ref) {
    return refName(schema.$ref);
  }
  if (schema.anyOf) {
    return schema.anyOf.map((item) => schemaType(item, components)).join(" | ");
  }
  if (schema.type === "null") {
    return "null";
  }
  if (schema.type === "string") {
    return "string";
  }
  if (schema.type === "integer" || schema.type === "number") {
    return "number";
  }
  if (schema.type === "boolean") {
    return "boolean";
  }
  if (schema.type === "array") {
    const itemType = schemaType(schema.items, components);
    return itemType.includes("|") ? `(${itemType})[]` : `${itemType}[]`;
  }
  if (schema.type === "object") {
    if (schema.additionalProperties) {
      return `Record<string, ${schemaType(schema.additionalProperties, components)}>`;
    }
    return inlineObjectType(schema, components);
  }
  throw new Error(`unsupported schema shape: ${JSON.stringify(schema)}`);
}

function inlineObjectType(schema, components) {
  const required = new Set(schema.required ?? []);
  const properties = schema.properties ?? {};
  const fields = Object.entries(properties).map(([name, propertySchema]) => {
    const optional = required.has(name) ? "" : "?";
    return `  ${JSON.stringify(name)}${optional}: ${schemaType(propertySchema, components)};`;
  });
  return `{\n${fields.join("\n")}\n}`;
}

function interfaceDeclaration(name, schema, components) {
  if (schema.type !== "object") {
    throw new Error(`component ${name} must be an object schema`);
  }
  return `export interface ${name} ${inlineObjectType(schema, components)}`;
}

function responseType(operation) {
  const schema = operation.responses?.["200"]?.content?.["application/json"]?.schema;
  if (!schema) {
    throw new Error(`operation ${operation.operationId} is missing a JSON 200 schema`);
  }
  return schemaType(schema, {});
}

function parameterType(parameter) {
  return schemaType(parameter.schema, {});
}

function parameterObjectType(parameters, location) {
  const selected = (parameters ?? []).filter((parameter) => parameter.in === location);
  if (selected.length === 0) {
    return null;
  }
  const fields = selected.map((parameter) => {
    const optional = parameter.required ? "" : "?";
    return `  ${JSON.stringify(parameter.name)}${optional}: ${parameterType(parameter)};`;
  });
  return `{\n${fields.join("\n")}\n}`;
}

function requestBodyType(operation) {
  const schema = operation.requestBody?.content?.["application/json"]?.schema;
  return schema ? schemaType(schema, {}) : null;
}

function generatePathExpression(path, hasPathParams) {
  if (!hasPathParams) {
    return JSON.stringify(path);
  }
  const expression = path.replaceAll(/\{([^}]+)\}/g, (_match, name) => `\${params.${name}}`);
  return `\`${expression}\``;
}

function generateOperation(path, method, operation) {
  if (!operation.operationId) {
    throw new Error(`operation at ${path} is missing operationId`);
  }
  const functionName = operationFunctionName(operation.operationId);
  const typeName = responseType(operation);
  const pathParamsType = parameterObjectType(operation.parameters, "path");
  const queryParamsType = parameterObjectType(operation.parameters, "query");
  const bodyType = requestBodyType(operation);
  const hasPathParams = Boolean(pathParamsType);
  const args = [];
  if (pathParamsType || queryParamsType) {
    args.push(`params: ${pathParamsType ?? "{}"}${queryParamsType ? ` & { query?: ${queryParamsType} }` : ""}`);
  }
  if (bodyType) {
    args.push(`body: ${bodyType}`);
  }
  args.push("init?: RequestInit");
  const methodOptions = method === "get" ? "" : `, method: ${JSON.stringify(method.toUpperCase())}`;
  const bodyOptions = bodyType
    ? `,
      body: JSON.stringify(body),
      headers: {
        "Content-Type": "application/json",
        ...init?.headers
      }`
    : "";
  const queryArg = queryParamsType ? "params.query" : "undefined";
  return `  async ${functionName}(${args.join(", ")}): Promise<${typeName}> {
    return this.request<${typeName}>(${generatePathExpression(path, hasPathParams)}, ${queryArg}, {
      ...init${methodOptions}${bodyOptions}
    });
  }`;
}

const openApi = JSON.parse(await readFile(openApiPath, "utf-8"));
const components = openApi.components?.schemas ?? {};
const componentDeclarations = Object.entries(components).map(([name, schema]) =>
  interfaceDeclaration(name, schema, components)
);

const operations = Object.entries(openApi.paths).flatMap(([path, methods]) =>
  Object.entries(methods).map(([method, operation]) => {
    if (!["get", "post"].includes(method)) {
      throw new Error(`unsupported method ${method.toUpperCase()} at ${path}`);
    }
    return generateOperation(path, method, operation);
  })
);

const generated = `/* eslint-disable */
// Generated by packages/typescript/api-client/scripts/generate-openapi-client.mjs.
// Source: docs/api/openapi.json.

${componentDeclarations.join("\n\n")}

export interface ApiClientOptions {
  baseUrl: string;
  fetcher?: typeof fetch;
}

export class ApiClient {
  private readonly baseUrl: string;
  private readonly fetcher: typeof fetch;

  constructor(options: ApiClientOptions) {
    this.baseUrl = options.baseUrl.replace(/\\/$/, "");
    this.fetcher = options.fetcher ?? fetch.bind(globalThis);
  }

${operations.join("\n\n")}

  private async request<ResponseBody>(
    path: string,
    query?: Record<string, string | number | boolean | null | undefined>,
    init?: RequestInit
  ): Promise<ResponseBody> {
    const url = new URL(\`\${this.baseUrl}\${path}\`);
    for (const [key, value] of Object.entries(query ?? {})) {
      if (value !== undefined && value !== null) {
        url.searchParams.set(key, String(value));
      }
    }
    const response = await this.fetcher(url.toString(), {
      ...init,
      headers: {
        Accept: "application/json",
        ...init?.headers
      }
    });
    if (!response.ok) {
      throw new ApiClientError(response.status, await response.text());
    }
    return (await response.json()) as ResponseBody;
  }
}

export class ApiClientError extends Error {
  constructor(
    readonly status: number,
    readonly body: string
  ) {
    super(\`API request failed with status \${status}\`);
  }
}
`;

await writeFile(outputPath, generated, "utf-8");
console.log(`wrote ${outputPath}`);
