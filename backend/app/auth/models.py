"""Database models for authentication and authorization."""

from typing import Optional
from uuid import UUID
from datetime import datetime

from sqlalchemy import String, Boolean, ForeignKey, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel

class User(BaseModel):
    """User account entity."""
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Relationships
    sessions: Mapped[list["Session"]] = relationship("Session", back_populates="user")
    memberships: Mapped[list["Membership"]] = relationship("Membership", back_populates="user")
    api_keys: Mapped[list["ApiKey"]] = relationship("ApiKey", back_populates="user")

class Organization(BaseModel):
    """Top-level organization/tenant."""
    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(String(255))
    billing_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Relationships
    workspaces: Mapped[list["Workspace"]] = relationship("Workspace", back_populates="organization")
    memberships: Mapped[list["Membership"]] = relationship("Membership", back_populates="organization")

class Workspace(BaseModel):
    """Workspace within an organization."""
    __tablename__ = "workspaces"

    name: Mapped[str] = mapped_column(String(255))
    organization_id: Mapped[UUID] = mapped_column(ForeignKey("organizations.id"))

    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="workspaces")
    memberships: Mapped[list["Membership"]] = relationship("Membership", back_populates="workspace")
    api_keys: Mapped[list["ApiKey"]] = relationship("ApiKey", back_populates="workspace")

class Role(BaseModel):
    """Role definition for RBAC."""
    __tablename__ = "roles"

    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    
    # Custom roles can belong to an organization
    organization_id: Mapped[Optional[UUID]] = mapped_column(ForeignKey("organizations.id"), nullable=True)

    # Relationships
    permissions: Mapped[list["Permission"]] = relationship("Permission", secondary="role_permissions")
    memberships: Mapped[list["Membership"]] = relationship("Membership", back_populates="role")

class Permission(BaseModel):
    """System permission."""
    __tablename__ = "permissions"

    name: Mapped[str] = mapped_column(String(100), unique=True)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

class RolePermission(BaseModel):
    """Association between roles and permissions."""
    __tablename__ = "role_permissions"

    role_id: Mapped[UUID] = mapped_column(ForeignKey("roles.id"))
    permission_id: Mapped[UUID] = mapped_column(ForeignKey("permissions.id"))

class Membership(BaseModel):
    """Associates a user with an organization or workspace and assigns a role."""
    __tablename__ = "memberships"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    role_id: Mapped[UUID] = mapped_column(ForeignKey("roles.id"))
    
    # A membership is either at the org level OR the workspace level
    organization_id: Mapped[Optional[UUID]] = mapped_column(ForeignKey("organizations.id"), nullable=True)
    workspace_id: Mapped[Optional[UUID]] = mapped_column(ForeignKey("workspaces.id"), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="memberships")
    organization: Mapped[Optional["Organization"]] = relationship("Organization", back_populates="memberships")
    workspace: Mapped[Optional["Workspace"]] = relationship("Workspace", back_populates="memberships")
    role: Mapped["Role"] = relationship("Role", back_populates="memberships")

class Session(BaseModel):
    """Active user session tracking."""
    __tablename__ = "sessions"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    refresh_token_jti: Mapped[str] = mapped_column(String(255), unique=True)
    user_agent: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    is_revoked: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="sessions")

class ApiKey(BaseModel):
    """Personal Access Tokens."""
    __tablename__ = "api_keys"

    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    workspace_id: Mapped[Optional[UUID]] = mapped_column(ForeignKey("workspaces.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(255))
    key_hash: Mapped[str] = mapped_column(String(255))
    prefix: Mapped[str] = mapped_column(String(10))
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    is_revoked: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="api_keys")
    workspace: Mapped[Optional["Workspace"]] = relationship("Workspace", back_populates="api_keys")

class AuditLog(BaseModel):
    """Security audit logs."""
    __tablename__ = "audit_logs"

    actor_id: Mapped[Optional[UUID]] = mapped_column(ForeignKey("users.id"), nullable=True)
    action: Mapped[str] = mapped_column(String(100))
    resource: Mapped[str] = mapped_column(String(100))
    resource_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    details: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
