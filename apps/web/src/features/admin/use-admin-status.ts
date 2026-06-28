"use client";

import { useQuery } from "@tanstack/react-query";

import { createApiClient } from "@/lib/api";

const apiClient = createApiClient();

export function useAdminStatus() {
  return useQuery({
    queryKey: ["admin-status"],
    queryFn: async () => {
      const [health, config, database, models] = await Promise.all([
        apiClient.getSystemHealth(),
        apiClient.getAdminConfig(),
        apiClient.getAdminDatabaseStatus(),
        apiClient.getAdminModelStatus()
      ]);
      return { health, config, database, models };
    }
  });
}

