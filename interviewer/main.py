from dotenv import load_dotenv

from livekit import agents
from livekit.agents import AgentSession, RoomInputOptions
from livekit.plugins import google, turn_detector, deepgram # Added imports
from interviewer_agent import InterviewerAgent
from models import get_google_realtime_model
from livekit.plugins.turn_detector.multilingual import MultilingualModel

load_dotenv()

async def entrypoint(ctx: agents.JobContext):
    session = AgentSession(
        allow_interruptions=True,
        llm=get_google_realtime_model(voice="charon"),
        # stt=google.STT(), # Added STT
        stt=deepgram.STT(model="nova-3", language="multi"), # Using Deepgram STT
        # turn_detector=turn_detector.SemanticTurnDetector(stt=google.STT()), # Added turn detector
        turn_detection=MultilingualModel()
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