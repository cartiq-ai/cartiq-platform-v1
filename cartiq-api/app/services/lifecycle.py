import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastworker.cli import ControlPlaneWorker, load_tasks
from fastworker.integration.fastapi import FastWorker

from services.nng_pubsub_compatibility import nng_pubsub

logger = logging.getLogger(__name__)

fw: FastWorker | None = None
_control_plane_task: asyncio.Task | None = None


@asynccontextmanager
async def lifespan_handler(app: FastAPI):
    global fw, _control_plane_task

    logger.info("Starting fastworker control plane...")
    load_tasks(["agents.handlers"])

    control_plane = ControlPlaneWorker()
    _control_plane_task = asyncio.create_task(control_plane.start())
    await asyncio.sleep(0.5)  # let control plane bind its sockets

    fw = FastWorker(app)
    app.state.fw = fw
    logger.info("FastWorker client connected to control plane")

    try:
        await nng_pubsub.connect()
        logger.info("NNG pub/sub service initialized")
    except Exception as e:
        logger.warning("NNG pub/sub initialization failed (non-fatal): %s", e)

    yield

    logger.info("Shutting down...")
    if _control_plane_task:
        control_plane.stop()
        _control_plane_task.cancel()
        try:
            await _control_plane_task
        except asyncio.CancelledError:
            pass
    try:
        await nng_pubsub.close()
    except Exception as e:
        logger.warning("NNG pub/sub shutdown error: %s", e)
