from dotenv import load_dotenv

from livekit import agents
from livekit.agents import AgentSession, RoomInputOptions
from livekit.plugins import google, turn_detector # Added imports
from interviewer_agent import InterviewerAgent
from models import get_google_realtime_model

load_dotenv()

async def entrypoint(ctx: agents.JobContext):
    session = AgentSession(
        allow_interruptions=True,
        llm=get_google_realtime_model(voice="echo"),
        stt=google.STT(), # Added STT
        turn_detector=turn_detector.SemanticTurnDetector(stt=google.STT()), # Added turn detector
    )
    
    await session.start(
        room=ctx.room,
        agent=InterviewerAgent(),
        room_input_options=RoomInputOptions(
            video_enabled=False,
        ),
    )


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))