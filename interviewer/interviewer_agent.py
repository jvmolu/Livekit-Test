import asyncio
import datetime
import time

from livekit.agents import Agent, function_tool, JobContext, RunContext
from livekit.agents.llm import ChatContext, ChatMessage
from prompts import INTERVIEWER_SYSTEM_PROMPT, INTERVIEW_SESSION_PROMPT

class InterviewerAgent(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=INTERVIEWER_SYSTEM_PROMPT,
        )
        self._current_phase = "introduction"
        self._start_time = time.time()
        self._phase_start_time = time.time()
        self._total_interview_duration = 20 * 60 # 20 minutes in seconds
        self._phase_durations = {
            "introduction": 2 * 60,
            "technical": 10 * 60,
            "behavioral": 5 * 60,
            "conclusion": 3 * 60,
        }
        self._chat_ctx: ChatContext = None # Will be set in on_enter

    async def on_enter(self, ctx: JobContext):
        self._chat_ctx = self.chat_ctx # Store chat context for later use
        await self._send_message(INTERVIEW_SESSION_PROMPT)
        asyncio.ensure_future(self._run_interview_flow())

    async def _send_message(self, text: str):
        await self.session.generate_reply(instructions=text)

    async def _run_interview_flow(self):
        await self._run_introduction_phase()
        await self._run_technical_phase()
        await self._run_behavioral_phase()
        await self._run_conclusion_phase()

    async def _run_introduction_phase(self):
        self._current_phase = "introduction"
        self._phase_start_time = time.time()
        await self._send_message("Please introduce yourself.")
        await self.session.wait_for_user_turn(timeout=self._phase_durations["introduction"])
        await self._send_message("Thank you for the introduction. Let's move on to the technical questions.")

    async def _run_technical_phase(self):
        self._current_phase = "technical"
        self._phase_start_time = time.time()
        resume_content = await self.read_resume()
        prompt = f"You are now in the technical interview phase. The user's resume is:\n{resume_content}\n\nAsk technical questions based on the resume. Keep track of the time. You have {self._phase_durations['technical'] / 60} minutes for this section."
        await self._send_message(prompt)
        await self.session.wait_for_user_turn(timeout=self._phase_durations["technical"])
        await self._send_message("We are now out of time for technical questions. Let's proceed to behavioral questions.")

    async def _run_behavioral_phase(self):
        self._current_phase = "behavioral"
        self._phase_start_time = time.time()
        prompt = f"You are now in the behavioral interview phase. Ask behavioral questions. Keep track of the time. You have {self._phase_durations['behavioral'] / 60} minutes for this section."
        await self._send_message(prompt)
        await self.session.wait_for_user_turn(timeout=self._phase_durations["behavioral"])
        await self._send_message("That concludes the behavioral questions.")

    async def _run_conclusion_phase(self):
        self._current_phase = "conclusion"
        self._phase_start_time = time.time()
        prompt = f"We are now in the conclusion phase. Do you have any questions for me? We have {self._phase_durations['conclusion'] / 60} minutes remaining for this section. After your questions, I will explain the next steps."
        await self._send_message(prompt)
        await self.session.wait_for_user_turn(timeout=self._phase_durations["conclusion"])
        await self._send_message("Thank you for your time. We will be in touch regarding the next steps.")
        # In a real application, you might want to end the session here.
        # For now, the agent will just stop speaking.

    @function_tool()
    async def get_current_time(self) -> str:
        """
        Get the current time.
        """
        return datetime.datetime.now().strftime("%H:%M:%S")

    @function_tool()
    async def get_remaining_interview_time(self) -> str:
        """
        Get the remaining time for the entire interview.
        """
        elapsed_time = time.time() - self._start_time
        remaining_time = self._total_interview_duration - elapsed_time
        if remaining_time <= 0:
            return "No time remaining for the interview."
        minutes = int(remaining_time // 60)
        seconds = int(remaining_time % 60)
        return f"{minutes} minutes and {seconds} seconds remaining for the interview."

    @function_tool()
    async def get_remaining_phase_time(self) -> str:
        """
        Get the remaining time for the current interview phase.
        """
        elapsed_phase_time = time.time() - self._phase_start_time
        remaining_phase_time = self._phase_durations.get(self._current_phase, 0) - elapsed_phase_time
        if remaining_phase_time <= 0:
            return f"No time remaining for the {self._current_phase} phase."
        minutes = int(remaining_phase_time // 60)
        seconds = int(remaining_phase_time % 60)
        return f"{minutes} minutes and {seconds} seconds remaining for the {self._current_phase} phase."

    @function_tool()
    async def read_resume(self) -> str:
        """
        Read the user's resume.
        """
        try:
            with open("C:\\Users\\anmol\\Desktop\\Coding\\LiveKitProjects\\Vision\\interviewer\\data\\resume.txt", "r") as f:
                return f.read()
        except FileNotFoundError:
            return "Resume file not found."
