from core.views.document import DocumentViewSet
from core.views.document_member import DocumentMemberViewSet
from core.views.document_version import DocumentVersionViewSet
from core.views.comment import CommentViewSet
from core.views.tag import TagViewSet
from core.views.audit_log import AuditLogViewSet

__all__ = [
    "DocumentViewSet",
    "DocumentMemberViewSet",
    "DocumentVersionViewSet",
    "CommentViewSet",
    "TagViewSet",
    "AuditLogViewSet",
]
