"""Application service dependency providers."""

from typing import Annotated

from equity_core.config import AppConfig
from equity_infra.sec import HttpSecMetadataClient
from equity_infra.sqlite import SQLiteUnitOfWork, create_sqlite_engine
from equity_infra.storage import ArtifactStore
from fastapi import Depends

from equity_api.dependencies.config import get_config
from equity_api.services.admin import AdminService
from equity_api.services.companies import CompanyMetadataService
from equity_api.services.filings import FilingDownloadService
from equity_api.services.xbrl import XbrlExtractionService

ConfigDependency = Annotated[AppConfig, Depends(get_config)]


def get_admin_service(config: ConfigDependency) -> AdminService:
    """Return the admin diagnostics service."""

    return AdminService(config)


def get_company_metadata_service(config: ConfigDependency) -> CompanyMetadataService:
    """Return the company metadata application service."""

    engine = create_sqlite_engine(config.database_path)
    return CompanyMetadataService(
        unit_of_work=SQLiteUnitOfWork(engine),
        sec_client=HttpSecMetadataClient(config.sec_user_agent),
    )


def get_filing_download_service(config: ConfigDependency) -> FilingDownloadService:
    """Return the filing download application service."""

    engine = create_sqlite_engine(config.database_path)
    return FilingDownloadService(
        unit_of_work=SQLiteUnitOfWork(engine),
        artifact_store=ArtifactStore(config.data_root),
        download_client=HttpSecMetadataClient(config.sec_user_agent),
    )


def get_xbrl_extraction_service(config: ConfigDependency) -> XbrlExtractionService:
    """Return the XBRL financial fact extraction service."""

    engine = create_sqlite_engine(config.database_path)
    return XbrlExtractionService(
        unit_of_work=SQLiteUnitOfWork(engine),
        xbrl_client=HttpSecMetadataClient(config.sec_user_agent),
    )
