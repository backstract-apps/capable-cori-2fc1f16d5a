from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_pinned_tools(
    request: Request,
    db: Session,
    raw_data: schemas.PostPinnedTools,
):
    user_id: Union[int, float] = raw_data.user_id
    module_type: str = raw_data.module_type
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "module_type": module_type,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
    }
    new_pinned_tools = models.PinnedTools(**record_to_be_added)
    db.add(new_pinned_tools)
    db.commit()
    db.refresh(new_pinned_tools)
    pinned_tools_inserted_record = new_pinned_tools.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pinned_tools_inserted_record": pinned_tools_inserted_record},
    }
    return res


async def get_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.Messages)

    messages_all = query.all()
    messages_all = (
        [new_data.to_dict() for new_data in messages_all]
        if messages_all
        else messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_all": messages_all},
    }
    return res


async def get_oauth_connections(
    request: Request,
    db: Session,
):

    query = db.query(models.OauthConnections)

    oauth_connections_all = query.all()
    oauth_connections_all = (
        [new_data.to_dict() for new_data in oauth_connections_all]
        if oauth_connections_all
        else oauth_connections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"oauth_connections_all": oauth_connections_all},
    }
    return res


async def get_saved_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedItems)
    query = query.filter(and_(models.SavedItems.id == id))

    saved_items_one = query.first()

    saved_items_one = (
        (
            saved_items_one.to_dict()
            if hasattr(saved_items_one, "to_dict")
            else vars(saved_items_one)
        )
        if saved_items_one
        else saved_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_items_one": saved_items_one},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def post_saved_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostSavedItems,
):
    user_id: Union[int, float] = raw_data.user_id
    source_message_id: Union[int, float] = raw_data.source_message_id
    item_type: str = raw_data.item_type
    title: str = raw_data.title
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "content": content,
        "user_id": user_id,
        "item_type": item_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "source_message_id": source_message_id,
    }
    new_saved_items = models.SavedItems(**record_to_be_added)
    db.add(new_saved_items)
    db.commit()
    db.refresh(new_saved_items)
    saved_items_inserted_record = new_saved_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_items_inserted_record": saved_items_inserted_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """pdC77xUfYewUyBxf1AhhdEDECZ6M240WPsALy8U6qcI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_user_usage_stats(
    request: Request,
    db: Session,
):

    query = db.query(models.UserUsageStats)

    user_usage_stats_all = query.all()
    user_usage_stats_all = (
        [new_data.to_dict() for new_data in user_usage_stats_all]
        if user_usage_stats_all
        else user_usage_stats_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_usage_stats_all": user_usage_stats_all},
    }
    return res


async def get_user_usage_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserUsageStats)
    query = query.filter(and_(models.UserUsageStats.id == id))

    user_usage_stats_one = query.first()

    user_usage_stats_one = (
        (
            user_usage_stats_one.to_dict()
            if hasattr(user_usage_stats_one, "to_dict")
            else vars(user_usage_stats_one)
        )
        if user_usage_stats_one
        else user_usage_stats_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_usage_stats_one": user_usage_stats_one},
    }
    return res


async def post_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    module_type: str = raw_data.module_type
    title: str = raw_data.title
    is_pinned: Union[int, float] = raw_data.is_pinned
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "tags": tags,
        "title": title,
        "user_id": user_id,
        "is_pinned": is_pinned,
        "module_type": module_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_sessions = models.Sessions(**record_to_be_added)
    db.add(new_sessions)
    db.commit()
    db.refresh(new_sessions)
    sessions_inserted_record = new_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_inserted_record": sessions_inserted_record},
    }
    return res


async def get_pinned_tools(
    request: Request,
    db: Session,
):

    query = db.query(models.PinnedTools)

    pinned_tools_all = query.all()
    pinned_tools_all = (
        [new_data.to_dict() for new_data in pinned_tools_all]
        if pinned_tools_all
        else pinned_tools_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pinned_tools_all": pinned_tools_all},
    }
    return res


async def get_pinned_tools_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PinnedTools)
    query = query.filter(and_(models.PinnedTools.id == id))

    pinned_tools_one = query.first()

    pinned_tools_one = (
        (
            pinned_tools_one.to_dict()
            if hasattr(pinned_tools_one, "to_dict")
            else vars(pinned_tools_one)
        )
        if pinned_tools_one
        else pinned_tools_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pinned_tools_one": pinned_tools_one},
    }
    return res


async def post_user_usage_stats(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserUsageStats,
):
    user_id: Union[int, float] = raw_data.user_id
    module_type: str = raw_data.module_type
    usage_date: str = convert_to_datetime(raw_data.usage_date)
    message_count: Union[int, float] = raw_data.message_count
    session_count: Union[int, float] = raw_data.session_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "usage_date": usage_date,
        "module_type": module_type,
        "created_at_dt": created_at_dt,
        "message_count": message_count,
        "session_count": session_count,
        "updated_at_dt": updated_at_dt,
    }
    new_user_usage_stats = models.UserUsageStats(**record_to_be_added)
    db.add(new_user_usage_stats)
    db.commit()
    db.refresh(new_user_usage_stats)
    user_usage_stats_inserted_record = new_user_usage_stats.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_usage_stats_inserted_record": user_usage_stats_inserted_record},
    }
    return res


async def get_saved_items(
    request: Request,
    db: Session,
):

    query = db.query(models.SavedItems)

    saved_items_all = query.all()
    saved_items_all = (
        [new_data.to_dict() for new_data in saved_items_all]
        if saved_items_all
        else saved_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_items_all": saved_items_all},
    }
    return res


async def get_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.Sessions)

    sessions_all = query.all()
    sessions_all = (
        [new_data.to_dict() for new_data in sessions_all]
        if sessions_all
        else sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_all": sessions_all},
    }
    return res


async def get_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    sessions_one = query.first()

    sessions_one = (
        (
            sessions_one.to_dict()
            if hasattr(sessions_one, "to_dict")
            else vars(sessions_one)
        )
        if sessions_one
        else sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_one": sessions_one},
    }
    return res


async def put_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    module_type: str = raw_data.module_type
    title: str = raw_data.title
    is_pinned: Union[int, float] = raw_data.is_pinned
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))
    sessions_edited_record = query.first()

    if sessions_edited_record:
        for key, value in {
            "id": id,
            "tags": tags,
            "title": title,
            "user_id": user_id,
            "is_pinned": is_pinned,
            "module_type": module_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(sessions_edited_record, key, value)

        db.commit()

        db.refresh(sessions_edited_record)

        sessions_edited_record = (
            sessions_edited_record.to_dict()
            if hasattr(sessions_edited_record, "to_dict")
            else vars(sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_edited_record": sessions_edited_record},
    }
    return res


async def delete_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sessions_deleted = record_to_delete.to_dict()
    else:
        sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_deleted": sessions_deleted},
    }
    return res


async def put_saved_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSavedItemsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    source_message_id: Union[int, float] = raw_data.source_message_id
    item_type: str = raw_data.item_type
    title: str = raw_data.title
    content: str = raw_data.content
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SavedItems)
    query = query.filter(and_(models.SavedItems.id == id))
    saved_items_edited_record = query.first()

    if saved_items_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "content": content,
            "user_id": user_id,
            "item_type": item_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "source_message_id": source_message_id,
        }.items():
            setattr(saved_items_edited_record, key, value)

        db.commit()

        db.refresh(saved_items_edited_record)

        saved_items_edited_record = (
            saved_items_edited_record.to_dict()
            if hasattr(saved_items_edited_record, "to_dict")
            else vars(saved_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_items_edited_record": saved_items_edited_record},
    }
    return res


async def delete_saved_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedItems)
    query = query.filter(and_(models.SavedItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        saved_items_deleted = record_to_delete.to_dict()
    else:
        saved_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_items_deleted": saved_items_deleted},
    }
    return res


async def put_pinned_tools_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPinnedToolsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    module_type: str = raw_data.module_type
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PinnedTools)
    query = query.filter(and_(models.PinnedTools.id == id))
    pinned_tools_edited_record = query.first()

    if pinned_tools_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "module_type": module_type,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
        }.items():
            setattr(pinned_tools_edited_record, key, value)

        db.commit()

        db.refresh(pinned_tools_edited_record)

        pinned_tools_edited_record = (
            pinned_tools_edited_record.to_dict()
            if hasattr(pinned_tools_edited_record, "to_dict")
            else vars(pinned_tools_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pinned_tools_edited_record": pinned_tools_edited_record},
    }
    return res


async def delete_pinned_tools_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PinnedTools)
    query = query.filter(and_(models.PinnedTools.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        pinned_tools_deleted = record_to_delete.to_dict()
    else:
        pinned_tools_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"pinned_tools_deleted": pinned_tools_deleted},
    }
    return res


async def get_session_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.SessionTags)

    session_tags_all = query.all()
    session_tags_all = (
        [new_data.to_dict() for new_data in session_tags_all]
        if session_tags_all
        else session_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_tags_all": session_tags_all},
    }
    return res


async def get_subscription_plans(
    request: Request,
    db: Session,
):

    query = db.query(models.SubscriptionPlans)

    subscription_plans_all = query.all()
    subscription_plans_all = (
        [new_data.to_dict() for new_data in subscription_plans_all]
        if subscription_plans_all
        else subscription_plans_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_all": subscription_plans_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def put_user_usage_stats_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserUsageStatsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    module_type: str = raw_data.module_type
    usage_date: str = convert_to_datetime(raw_data.usage_date)
    message_count: Union[int, float] = raw_data.message_count
    session_count: Union[int, float] = raw_data.session_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserUsageStats)
    query = query.filter(and_(models.UserUsageStats.id == id))
    user_usage_stats_edited_record = query.first()

    if user_usage_stats_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "usage_date": usage_date,
            "module_type": module_type,
            "created_at_dt": created_at_dt,
            "message_count": message_count,
            "session_count": session_count,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_usage_stats_edited_record, key, value)

        db.commit()

        db.refresh(user_usage_stats_edited_record)

        user_usage_stats_edited_record = (
            user_usage_stats_edited_record.to_dict()
            if hasattr(user_usage_stats_edited_record, "to_dict")
            else vars(user_usage_stats_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_usage_stats_edited_record": user_usage_stats_edited_record},
    }
    return res


async def delete_user_usage_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserUsageStats)
    query = query.filter(and_(models.UserUsageStats.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_usage_stats_deleted = record_to_delete.to_dict()
    else:
        user_usage_stats_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_usage_stats_deleted": user_usage_stats_deleted},
    }
    return res


async def get_notification_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationPreferences)

    notification_preferences_all = query.all()
    notification_preferences_all = (
        [new_data.to_dict() for new_data in notification_preferences_all]
        if notification_preferences_all
        else notification_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_all": notification_preferences_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def get_admin_audit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AdminAuditLogs)

    admin_audit_logs_all = query.all()
    admin_audit_logs_all = (
        [new_data.to_dict() for new_data in admin_audit_logs_all]
        if admin_audit_logs_all
        else admin_audit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_all": admin_audit_logs_all},
    }
    return res


async def get_subscription_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))

    subscription_plans_one = query.first()

    subscription_plans_one = (
        (
            subscription_plans_one.to_dict()
            if hasattr(subscription_plans_one, "to_dict")
            else vars(subscription_plans_one)
        )
        if subscription_plans_one
        else subscription_plans_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_one": subscription_plans_one},
    }
    return res


async def get_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    notification_preferences_one = query.first()

    notification_preferences_one = (
        (
            notification_preferences_one.to_dict()
            if hasattr(notification_preferences_one, "to_dict")
            else vars(notification_preferences_one)
        )
        if notification_preferences_one
        else notification_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_one": notification_preferences_one},
    }
    return res


async def post_notification_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    email_product_updates: Union[int, float] = raw_data.email_product_updates
    email_usage_reports: Union[int, float] = raw_data.email_usage_reports
    email_security_alerts: Union[int, float] = raw_data.email_security_alerts
    in_app_tips: Union[int, float] = raw_data.in_app_tips
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "in_app_tips": in_app_tips,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "email_usage_reports": email_usage_reports,
        "email_product_updates": email_product_updates,
        "email_security_alerts": email_security_alerts,
    }
    new_notification_preferences = models.NotificationPreferences(**record_to_be_added)
    db.add(new_notification_preferences)
    db.commit()
    db.refresh(new_notification_preferences)
    notification_preferences_inserted_record = new_notification_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_inserted_record": notification_preferences_inserted_record
        },
    }
    return res


async def put_notification_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    email_product_updates: Union[int, float] = raw_data.email_product_updates
    email_usage_reports: Union[int, float] = raw_data.email_usage_reports
    email_security_alerts: Union[int, float] = raw_data.email_security_alerts
    in_app_tips: Union[int, float] = raw_data.in_app_tips
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))
    notification_preferences_edited_record = query.first()

    if notification_preferences_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "in_app_tips": in_app_tips,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "email_usage_reports": email_usage_reports,
            "email_product_updates": email_product_updates,
            "email_security_alerts": email_security_alerts,
        }.items():
            setattr(notification_preferences_edited_record, key, value)

        db.commit()

        db.refresh(notification_preferences_edited_record)

        notification_preferences_edited_record = (
            notification_preferences_edited_record.to_dict()
            if hasattr(notification_preferences_edited_record, "to_dict")
            else vars(notification_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_preferences_edited_record": notification_preferences_edited_record
        },
    }
    return res


async def delete_notification_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationPreferences)
    query = query.filter(and_(models.NotificationPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_preferences_deleted = record_to_delete.to_dict()
    else:
        notification_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_preferences_deleted": notification_preferences_deleted},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    subscription_plan: str = raw_data.subscription_plan
    oauth_provider: str = raw_data.oauth_provider
    oauth_provider_id: str = raw_data.oauth_provider_id
    last_login_at_dt: str = convert_to_datetime(raw_data.last_login_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "avatar_url": avatar_url,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "oauth_provider": oauth_provider,
        "last_login_at_dt": last_login_at_dt,
        "oauth_provider_id": oauth_provider_id,
        "subscription_plan": subscription_plan,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    subscription_plan: str = raw_data.subscription_plan
    oauth_provider: str = raw_data.oauth_provider
    oauth_provider_id: str = raw_data.oauth_provider_id
    last_login_at_dt: str = convert_to_datetime(raw_data.last_login_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "oauth_provider": oauth_provider,
            "last_login_at_dt": last_login_at_dt,
            "oauth_provider_id": oauth_provider_id,
            "subscription_plan": subscription_plan,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """pdC77xUfYewUyBxf1AhhdEDECZ6M240WPsALy8U6qcI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_session_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionTags)
    query = query.filter(and_(models.SessionTags.id == id))

    session_tags_one = query.first()

    session_tags_one = (
        (
            session_tags_one.to_dict()
            if hasattr(session_tags_one, "to_dict")
            else vars(session_tags_one)
        )
        if session_tags_one
        else session_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_tags_one": session_tags_one},
    }
    return res


async def post_session_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessionTags,
):
    session_id: Union[int, float] = raw_data.session_id
    tag_name: str = raw_data.tag_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tag_name": tag_name,
        "session_id": session_id,
        "created_at_dt": created_at_dt,
    }
    new_session_tags = models.SessionTags(**record_to_be_added)
    db.add(new_session_tags)
    db.commit()
    db.refresh(new_session_tags)
    session_tags_inserted_record = new_session_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_tags_inserted_record": session_tags_inserted_record},
    }
    return res


async def put_session_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionTagsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    tag_name: str = raw_data.tag_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SessionTags)
    query = query.filter(and_(models.SessionTags.id == id))
    session_tags_edited_record = query.first()

    if session_tags_edited_record:
        for key, value in {
            "id": id,
            "tag_name": tag_name,
            "session_id": session_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(session_tags_edited_record, key, value)

        db.commit()

        db.refresh(session_tags_edited_record)

        session_tags_edited_record = (
            session_tags_edited_record.to_dict()
            if hasattr(session_tags_edited_record, "to_dict")
            else vars(session_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_tags_edited_record": session_tags_edited_record},
    }
    return res


async def delete_session_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionTags)
    query = query.filter(and_(models.SessionTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        session_tags_deleted = record_to_delete.to_dict()
    else:
        session_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_tags_deleted": session_tags_deleted},
    }
    return res


async def get_oauth_connections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OauthConnections)
    query = query.filter(and_(models.OauthConnections.id == id))

    oauth_connections_one = query.first()

    oauth_connections_one = (
        (
            oauth_connections_one.to_dict()
            if hasattr(oauth_connections_one, "to_dict")
            else vars(oauth_connections_one)
        )
        if oauth_connections_one
        else oauth_connections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"oauth_connections_one": oauth_connections_one},
    }
    return res


async def post_oauth_connections(
    request: Request,
    db: Session,
    raw_data: schemas.PostOauthConnections,
):
    user_id: Union[int, float] = raw_data.user_id
    provider: str = raw_data.provider
    provider_user_id: str = raw_data.provider_user_id
    provider_email: str = raw_data.provider_email
    access_token: str = raw_data.access_token
    refresh_token: str = raw_data.refresh_token
    token_expires_at_dt: str = convert_to_datetime(raw_data.token_expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "provider": provider,
        "access_token": access_token,
        "created_at_dt": created_at_dt,
        "refresh_token": refresh_token,
        "updated_at_dt": updated_at_dt,
        "provider_email": provider_email,
        "provider_user_id": provider_user_id,
        "token_expires_at_dt": token_expires_at_dt,
    }
    new_oauth_connections = models.OauthConnections(**record_to_be_added)
    db.add(new_oauth_connections)
    db.commit()
    db.refresh(new_oauth_connections)
    oauth_connections_inserted_record = new_oauth_connections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "oauth_connections_inserted_record": oauth_connections_inserted_record
        },
    }
    return res


async def put_oauth_connections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOauthConnectionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    provider: str = raw_data.provider
    provider_user_id: str = raw_data.provider_user_id
    provider_email: str = raw_data.provider_email
    access_token: str = raw_data.access_token
    refresh_token: str = raw_data.refresh_token
    token_expires_at_dt: str = convert_to_datetime(raw_data.token_expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.OauthConnections)
    query = query.filter(and_(models.OauthConnections.id == id))
    oauth_connections_edited_record = query.first()

    if oauth_connections_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "provider": provider,
            "access_token": access_token,
            "created_at_dt": created_at_dt,
            "refresh_token": refresh_token,
            "updated_at_dt": updated_at_dt,
            "provider_email": provider_email,
            "provider_user_id": provider_user_id,
            "token_expires_at_dt": token_expires_at_dt,
        }.items():
            setattr(oauth_connections_edited_record, key, value)

        db.commit()

        db.refresh(oauth_connections_edited_record)

        oauth_connections_edited_record = (
            oauth_connections_edited_record.to_dict()
            if hasattr(oauth_connections_edited_record, "to_dict")
            else vars(oauth_connections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"oauth_connections_edited_record": oauth_connections_edited_record},
    }
    return res


async def delete_oauth_connections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OauthConnections)
    query = query.filter(and_(models.OauthConnections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        oauth_connections_deleted = record_to_delete.to_dict()
    else:
        oauth_connections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"oauth_connections_deleted": oauth_connections_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_admin_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminAuditLogs)
    query = query.filter(and_(models.AdminAuditLogs.id == id))

    admin_audit_logs_one = query.first()

    admin_audit_logs_one = (
        (
            admin_audit_logs_one.to_dict()
            if hasattr(admin_audit_logs_one, "to_dict")
            else vars(admin_audit_logs_one)
        )
        if admin_audit_logs_one
        else admin_audit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_one": admin_audit_logs_one},
    }
    return res


async def post_admin_audit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAdminAuditLogs,
):
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    action_type: str = raw_data.action_type
    target_user_id: Union[int, float] = raw_data.target_user_id
    action_detail: str = raw_data.action_detail
    ip_address: str = raw_data.ip_address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "ip_address": ip_address,
        "action_type": action_type,
        "action_detail": action_detail,
        "admin_user_id": admin_user_id,
        "created_at_dt": created_at_dt,
        "target_user_id": target_user_id,
    }
    new_admin_audit_logs = models.AdminAuditLogs(**record_to_be_added)
    db.add(new_admin_audit_logs)
    db.commit()
    db.refresh(new_admin_audit_logs)
    admin_audit_logs_inserted_record = new_admin_audit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_inserted_record": admin_audit_logs_inserted_record},
    }
    return res


async def put_admin_audit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAdminAuditLogsId,
):
    id: str = raw_data.id
    admin_user_id: Union[int, float] = raw_data.admin_user_id
    action_type: str = raw_data.action_type
    target_user_id: Union[int, float] = raw_data.target_user_id
    action_detail: str = raw_data.action_detail
    ip_address: str = raw_data.ip_address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AdminAuditLogs)
    query = query.filter(and_(models.AdminAuditLogs.id == id))
    admin_audit_logs_edited_record = query.first()

    if admin_audit_logs_edited_record:
        for key, value in {
            "id": id,
            "ip_address": ip_address,
            "action_type": action_type,
            "action_detail": action_detail,
            "admin_user_id": admin_user_id,
            "created_at_dt": created_at_dt,
            "target_user_id": target_user_id,
        }.items():
            setattr(admin_audit_logs_edited_record, key, value)

        db.commit()

        db.refresh(admin_audit_logs_edited_record)

        admin_audit_logs_edited_record = (
            admin_audit_logs_edited_record.to_dict()
            if hasattr(admin_audit_logs_edited_record, "to_dict")
            else vars(admin_audit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_edited_record": admin_audit_logs_edited_record},
    }
    return res


async def delete_admin_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminAuditLogs)
    query = query.filter(and_(models.AdminAuditLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        admin_audit_logs_deleted = record_to_delete.to_dict()
    else:
        admin_audit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_audit_logs_deleted": admin_audit_logs_deleted},
    }
    return res


async def post_subscription_plans(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubscriptionPlans,
):
    plan_name: str = raw_data.plan_name
    display_label: str = raw_data.display_label
    daily_message_limit: Union[int, float] = raw_data.daily_message_limit
    max_file_upload_mb: Union[int, float] = raw_data.max_file_upload_mb
    history_retention_days: Union[int, float] = raw_data.history_retention_days
    has_advanced_models: Union[int, float] = raw_data.has_advanced_models
    has_priority_processing: Union[int, float] = raw_data.has_priority_processing
    monthly_price_usd: float = raw_data.monthly_price_usd
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "plan_name": plan_name,
        "created_at_dt": created_at_dt,
        "display_label": display_label,
        "updated_at_dt": updated_at_dt,
        "monthly_price_usd": monthly_price_usd,
        "max_file_upload_mb": max_file_upload_mb,
        "daily_message_limit": daily_message_limit,
        "has_advanced_models": has_advanced_models,
        "history_retention_days": history_retention_days,
        "has_priority_processing": has_priority_processing,
    }
    new_subscription_plans = models.SubscriptionPlans(**record_to_be_added)
    db.add(new_subscription_plans)
    db.commit()
    db.refresh(new_subscription_plans)
    subscription_plans_inserted_record = new_subscription_plans.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "subscription_plans_inserted_record": subscription_plans_inserted_record
        },
    }
    return res


async def put_subscription_plans_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubscriptionPlansId,
):
    id: str = raw_data.id
    plan_name: str = raw_data.plan_name
    display_label: str = raw_data.display_label
    daily_message_limit: Union[int, float] = raw_data.daily_message_limit
    max_file_upload_mb: Union[int, float] = raw_data.max_file_upload_mb
    history_retention_days: Union[int, float] = raw_data.history_retention_days
    has_advanced_models: Union[int, float] = raw_data.has_advanced_models
    has_priority_processing: Union[int, float] = raw_data.has_priority_processing
    monthly_price_usd: float = raw_data.monthly_price_usd
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))
    subscription_plans_edited_record = query.first()

    if subscription_plans_edited_record:
        for key, value in {
            "id": id,
            "plan_name": plan_name,
            "created_at_dt": created_at_dt,
            "display_label": display_label,
            "updated_at_dt": updated_at_dt,
            "monthly_price_usd": monthly_price_usd,
            "max_file_upload_mb": max_file_upload_mb,
            "daily_message_limit": daily_message_limit,
            "has_advanced_models": has_advanced_models,
            "history_retention_days": history_retention_days,
            "has_priority_processing": has_priority_processing,
        }.items():
            setattr(subscription_plans_edited_record, key, value)

        db.commit()

        db.refresh(subscription_plans_edited_record)

        subscription_plans_edited_record = (
            subscription_plans_edited_record.to_dict()
            if hasattr(subscription_plans_edited_record, "to_dict")
            else vars(subscription_plans_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_edited_record": subscription_plans_edited_record},
    }
    return res


async def delete_subscription_plans_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SubscriptionPlans)
    query = query.filter(and_(models.SubscriptionPlans.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subscription_plans_deleted = record_to_delete.to_dict()
    else:
        subscription_plans_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscription_plans_deleted": subscription_plans_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJ4Z2FtaW5nb3A0MEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICIyZjlmYjAzZjdmYjM0ZDgwODJlMTgzMjUyMTQ1ZDdkMyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJ4Z2FtaW5nb3AiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODIwOTY4NDUsICJleHBpcnlfdGltZSI6IDE3ODIwOTY4NDV9COu4iw-clwHZDyQdG_efnLvaoBcqCqTkVmmvwQodccdaMT2Nu74zzJAC0c7h6NU6MRpO5LW16wUVMlvPErMQDw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_c29cf01544a2498c8cdf29b47829db06",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    messages_one = query.first()

    messages_one = (
        (
            messages_one.to_dict()
            if hasattr(messages_one, "to_dict")
            else vars(messages_one)
        )
        if messages_one
        else messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_one": messages_one},
    }
    return res


async def post_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessages,
):
    session_id: Union[int, float] = raw_data.session_id
    role: str = raw_data.role
    content: str = raw_data.content
    content_type: str = raw_data.content_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "content": content,
        "session_id": session_id,
        "content_type": content_type,
        "created_at_dt": created_at_dt,
    }
    new_messages = models.Messages(**record_to_be_added)
    db.add(new_messages)
    db.commit()
    db.refresh(new_messages)
    messages_inserted_record = new_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_inserted_record": messages_inserted_record},
    }
    return res


async def put_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessagesId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    role: str = raw_data.role
    content: str = raw_data.content
    content_type: str = raw_data.content_type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))
    messages_edited_record = query.first()

    if messages_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "content": content,
            "session_id": session_id,
            "content_type": content_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(messages_edited_record, key, value)

        db.commit()

        db.refresh(messages_edited_record)

        messages_edited_record = (
            messages_edited_record.to_dict()
            if hasattr(messages_edited_record, "to_dict")
            else vars(messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_edited_record": messages_edited_record},
    }
    return res


async def delete_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        messages_deleted = record_to_delete.to_dict()
    else:
        messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_deleted": messages_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """pdC77xUfYewUyBxf1AhhdEDECZ6M240WPsALy8U6qcI=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
