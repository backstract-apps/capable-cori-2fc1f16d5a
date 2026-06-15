from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AdminAuditLogs(BaseModel):
    admin_user_id: int
    action_type: str
    target_user_id: Optional[Union[int, float]]=None
    action_detail: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAdminAuditLogs(BaseModel):
    admin_user_id: int
    action_type: str
    target_user_id: Optional[Union[int, float]]=None
    action_detail: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Messages(BaseModel):
    session_id: int
    role: str
    content: str
    content_type: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadMessages(BaseModel):
    session_id: int
    role: str
    content: str
    content_type: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationPreferences(BaseModel):
    user_id: int
    email_product_updates: Optional[Union[int, float]]=None
    email_usage_reports: Optional[Union[int, float]]=None
    email_security_alerts: Optional[Union[int, float]]=None
    in_app_tips: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadNotificationPreferences(BaseModel):
    user_id: int
    email_product_updates: Optional[Union[int, float]]=None
    email_usage_reports: Optional[Union[int, float]]=None
    email_security_alerts: Optional[Union[int, float]]=None
    in_app_tips: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OauthConnections(BaseModel):
    user_id: int
    provider: str
    provider_user_id: str
    provider_email: Optional[str]=None
    access_token: Optional[str]=None
    refresh_token: Optional[str]=None
    token_expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadOauthConnections(BaseModel):
    user_id: int
    provider: str
    provider_user_id: str
    provider_email: Optional[str]=None
    access_token: Optional[str]=None
    refresh_token: Optional[str]=None
    token_expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PinnedTools(BaseModel):
    user_id: int
    module_type: str
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPinnedTools(BaseModel):
    user_id: int
    module_type: str
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    subscription_plan: Optional[str]=None
    oauth_provider: Optional[str]=None
    oauth_provider_id: Optional[str]=None
    last_login_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    subscription_plan: Optional[str]=None
    oauth_provider: Optional[str]=None
    oauth_provider_id: Optional[str]=None
    last_login_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SavedItems(BaseModel):
    user_id: int
    source_message_id: Optional[Union[int, float]]=None
    item_type: str
    title: Optional[str]=None
    content: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSavedItems(BaseModel):
    user_id: int
    source_message_id: Optional[Union[int, float]]=None
    item_type: str
    title: Optional[str]=None
    content: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SessionTags(BaseModel):
    session_id: int
    tag_name: str
    created_at_dt: Optional[Any]=None


class ReadSessionTags(BaseModel):
    session_id: int
    tag_name: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Sessions(BaseModel):
    user_id: int
    module_type: str
    title: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSessions(BaseModel):
    user_id: int
    module_type: str
    title: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SubscriptionPlans(BaseModel):
    plan_name: str
    display_label: str
    daily_message_limit: Optional[Union[int, float]]=None
    max_file_upload_mb: Optional[Union[int, float]]=None
    history_retention_days: Optional[Union[int, float]]=None
    has_advanced_models: Optional[Union[int, float]]=None
    has_priority_processing: Optional[Union[int, float]]=None
    monthly_price_usd: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSubscriptionPlans(BaseModel):
    plan_name: str
    display_label: str
    daily_message_limit: Optional[Union[int, float]]=None
    max_file_upload_mb: Optional[Union[int, float]]=None
    history_retention_days: Optional[Union[int, float]]=None
    has_advanced_models: Optional[Union[int, float]]=None
    has_priority_processing: Optional[Union[int, float]]=None
    monthly_price_usd: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserUsageStats(BaseModel):
    user_id: int
    module_type: str
    usage_date: str
    message_count: Optional[Union[int, float]]=None
    session_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserUsageStats(BaseModel):
    user_id: int
    module_type: str
    usage_date: str
    message_count: Optional[Union[int, float]]=None
    session_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPinnedTools(BaseModel):
    user_id: Union[int, float] = Field(...)
    module_type: str = Field(..., max_length=20)
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSavedItems(BaseModel):
    user_id: Union[int, float] = Field(...)
    source_message_id: Optional[Union[int, float]]=None
    item_type: str = Field(..., max_length=30)
    title: Optional[str]=None
    content: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessions(BaseModel):
    user_id: Union[int, float] = Field(...)
    module_type: str = Field(..., max_length=20)
    title: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserUsageStats(BaseModel):
    user_id: Union[int, float] = Field(...)
    module_type: str = Field(..., max_length=20)
    usage_date: str = Field(..., max_length=100)
    message_count: Optional[Union[int, float]]=None
    session_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    module_type: str = Field(..., max_length=20)
    title: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSavedItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    source_message_id: Optional[Union[int, float]]=None
    item_type: str = Field(..., max_length=30)
    title: Optional[str]=None
    content: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPinnedToolsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    module_type: str = Field(..., max_length=20)
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserUsageStatsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    module_type: str = Field(..., max_length=20)
    usage_date: str = Field(..., max_length=100)
    message_count: Optional[Union[int, float]]=None
    session_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationPreferences(BaseModel):
    user_id: Union[int, float] = Field(...)
    email_product_updates: Optional[Union[int, float]]=None
    email_usage_reports: Optional[Union[int, float]]=None
    email_security_alerts: Optional[Union[int, float]]=None
    in_app_tips: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    email_product_updates: Optional[Union[int, float]]=None
    email_usage_reports: Optional[Union[int, float]]=None
    email_security_alerts: Optional[Union[int, float]]=None
    in_app_tips: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    subscription_plan: Optional[str]=None
    oauth_provider: Optional[str]=None
    oauth_provider_id: Optional[str]=None
    last_login_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    avatar_url: Optional[str]=None
    subscription_plan: Optional[str]=None
    oauth_provider: Optional[str]=None
    oauth_provider_id: Optional[str]=None
    last_login_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSessionTags(BaseModel):
    session_id: Union[int, float] = Field(...)
    tag_name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    tag_name: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOauthConnections(BaseModel):
    user_id: Union[int, float] = Field(...)
    provider: str = Field(..., max_length=50)
    provider_user_id: str = Field(..., max_length=255)
    provider_email: Optional[str]=None
    access_token: Optional[str]=None
    refresh_token: Optional[str]=None
    token_expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOauthConnectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    provider: str = Field(..., max_length=50)
    provider_user_id: str = Field(..., max_length=255)
    provider_email: Optional[str]=None
    access_token: Optional[str]=None
    refresh_token: Optional[str]=None
    token_expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAdminAuditLogs(BaseModel):
    admin_user_id: Union[int, float] = Field(...)
    action_type: str = Field(..., max_length=50)
    target_user_id: Optional[Union[int, float]]=None
    action_detail: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAdminAuditLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    admin_user_id: Union[int, float] = Field(...)
    action_type: str = Field(..., max_length=50)
    target_user_id: Optional[Union[int, float]]=None
    action_detail: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubscriptionPlans(BaseModel):
    plan_name: str = Field(..., max_length=20)
    display_label: str = Field(..., max_length=100)
    daily_message_limit: Optional[Union[int, float]]=None
    max_file_upload_mb: Optional[Union[int, float]]=None
    history_retention_days: Optional[Union[int, float]]=None
    has_advanced_models: Optional[Union[int, float]]=None
    has_priority_processing: Optional[Union[int, float]]=None
    monthly_price_usd: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubscriptionPlansId(BaseModel):
    id: str = Field(..., max_length=100)
    plan_name: str = Field(..., max_length=20)
    display_label: str = Field(..., max_length=100)
    daily_message_limit: Optional[Union[int, float]]=None
    max_file_upload_mb: Optional[Union[int, float]]=None
    history_retention_days: Optional[Union[int, float]]=None
    has_advanced_models: Optional[Union[int, float]]=None
    has_priority_processing: Optional[Union[int, float]]=None
    monthly_price_usd: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMessages(BaseModel):
    session_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    content: str = Field(..., max_length=100)
    content_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    content: str = Field(..., max_length=100)
    content_type: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetSavedItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_saved_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserUsageStatsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_usage_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPinnedToolsIdQueryParams(BaseModel):
    """Query parameter validation for get_pinned_tools_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSavedItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_saved_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePinnedToolsIdQueryParams(BaseModel):
    """Query parameter validation for delete_pinned_tools_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserUsageStatsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_usage_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubscriptionPlansIdQueryParams(BaseModel):
    """Query parameter validation for get_subscription_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_session_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_session_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOauthConnectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_oauth_connections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOauthConnectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_oauth_connections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAdminAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_admin_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAdminAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_admin_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubscriptionPlansIdQueryParams(BaseModel):
    """Query parameter validation for delete_subscription_plans_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
