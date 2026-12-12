import logging

logger = logging.getLogger(__name__)


async def _publish_progress(
    session_id: str, event_type: str, data: dict, user_id: str | None = None
) -> None:
    try:
        from services.nng_pubsub_compatibility import nng_pubsub

        pubsub = nng_pubsub
        if pubsub:
            msg = {"type": event_type, "session_id": session_id, **data}
            await pubsub.publish(f"agent:{session_id}", msg)
            if user_id is not None:
                broadcast_msg = {**msg, "user_id": user_id}
                await pubsub.publish("events", broadcast_msg)
    except Exception:
        logger.debug("Failed to publish progress for %s", session_id, exc_info=True)


async def agent_search(
    session_id: str, query: str, user_id: str | None = None
) -> dict:
    from claude_agent_sdk import query as run_query
    from claude_agent_sdk.types import AssistantMessage, ResultMessage
    from .agent_factory import create_shopping_agent

    logger.info("agent_search: session=%s query=%s", session_id, query)

    options = create_shopping_agent(session_id=session_id)

    await _publish_progress(session_id, "started", {"query": query}, user_id=user_id)

    result_text = ""
    try:
        async for message in run_query(prompt=query, options=options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if hasattr(block, "text"):
                        result_text += block.text
                        await _publish_progress(
                            session_id, "progress", {"text": block.text}, user_id=user_id
                        )
            elif isinstance(message, ResultMessage):
                await _publish_progress(
                    session_id, "complete", {"result": result_text or str(message)}, user_id=user_id
                )
                return {"result": result_text or str(message)}

    except Exception as e:
        logger.error("agent_search failed for %s: %s", session_id, e)
        await _publish_progress(session_id, "error", {"message": str(e)}, user_id=user_id)
        raise

    await _publish_progress(session_id, "complete", {"result": result_text}, user_id=user_id)
    return {"result": result_text}


async def agent_crawler_config(
    session_id: str, domain: str, user_id: str | None = None
) -> dict:
    from claude_agent_sdk import query as run_query
    from claude_agent_sdk.types import AssistantMessage, ResultMessage
    from .agent_factory import create_crawler_config_agent

    logger.info("agent_crawler_config: session=%s domain=%s", session_id, domain)

    options = create_crawler_config_agent(session_id=session_id)
    prompt = f"Analyze the e-commerce website at {domain} and generate a complete crawler configuration file."

    await _publish_progress(session_id, "started", {"domain": domain}, user_id=user_id)

    result_text = ""
    try:
        async for message in run_query(prompt=prompt, options=options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if hasattr(block, "text"):
                        result_text += block.text
                        await _publish_progress(
                            session_id, "progress", {"text": block.text}, user_id=user_id
                        )
            elif isinstance(message, ResultMessage):
                await _publish_progress(
                    session_id, "complete", {"result": result_text or str(message)}, user_id=user_id
                )
                return {"result": result_text or str(message)}

    except Exception as e:
        logger.error("agent_crawler_config failed for %s: %s", session_id, e)
        await _publish_progress(session_id, "error", {"message": str(e)}, user_id=user_id)
        raise

    await _publish_progress(session_id, "complete", {"result": result_text}, user_id=user_id)
    return {"result": result_text}
