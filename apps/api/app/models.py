"""Import every model so Base.metadata is complete for migrations and create_all."""

from app.domains.administration.audit import AuditLog  # noqa: F401
from app.domains.catalog.models import (  # noqa: F401
    Collection,
    Mission,
    Provider,
    ProviderHealthCheck,
    Sensor,
    UsageMetric,
)
from app.domains.downloads.models import DownloadEvent, DownloadJob  # noqa: F401
from app.domains.identity.models import RefreshToken, Role, User  # noqa: F401
from app.domains.raster_analysis.models import AnalysisJob  # noqa: F401
from app.domains.workspace.models import SavedAOI  # noqa: F401
