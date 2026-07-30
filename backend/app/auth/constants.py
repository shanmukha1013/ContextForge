"""Authentication constants."""

from datetime import timedelta

ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7
EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS = 24
PASSWORD_RESET_TOKEN_EXPIRE_HOURS = 1

JWT_ALGORITHM = "HS256"

# Password Policies
MIN_PASSWORD_LENGTH = 12
REQUIRE_UPPERCASE = True
REQUIRE_LOWERCASE = True
REQUIRE_NUMBERS = True
REQUIRE_SPECIAL_CHARACTERS = True

# Roles
ROLE_OWNER = "Owner"
ROLE_ADMIN = "Admin"
ROLE_MANAGER = "Manager"
ROLE_EDITOR = "Editor"
ROLE_VIEWER = "Viewer"
ROLE_GUEST = "Guest"

# Permissions
PERM_DOCUMENTS_READ = "documents.read"
PERM_DOCUMENTS_WRITE = "documents.write"
PERM_DOCUMENTS_DELETE = "documents.delete"
PERM_COLLECTIONS_READ = "collections.read"
PERM_COLLECTIONS_WRITE = "collections.write"
PERM_COLLECTIONS_DELETE = "collections.delete"
PERM_CHAT_CREATE = "chat.create"
PERM_CHAT_READ = "chat.read"
PERM_CHAT_DELETE = "chat.delete"
PERM_USERS_MANAGE = "users.manage"
PERM_SETTINGS_MANAGE = "settings.manage"
PERM_ANALYTICS_READ = "analytics.read"
PERM_ADMIN_FULL = "admin.full"
