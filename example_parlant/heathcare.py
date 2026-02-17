# healthcare.py

from dotenv import load_dotenv
load_dotenv()

import parlant.sdk as p
import asyncio
from datetime import datetime
from document_tool import document_guideline_tool

# --------------------------------------------------
# Mock / placeholders (REQUIRED to avoid crashes)
# --------------------------------------------------
class MY_DB:
    @staticmethod
    async def get_lab_results(customer_id):
        return None  # Replace with real DB logic


@p.tool
async def get_insurance_providers(context: p.ToolContext) -> p.ToolResult:
    return p.ToolResult(
        data=["Aetna", "Blue Cross", "United Healthcare"]
    )

# --------------------------------------------------
# Glossary
# --------------------------------------------------
async def add_domain_glossary(agent: p.Agent) -> None:
    await agent.create_term(
        name="Office Phone Number",
        description="The phone number of our office is +1-234-567-8900",
    )

    await agent.create_term(
        name="Office Hours",
        description="Monday to Friday, 9 AM to 5 PM",
    )

# --------------------------------------------------
# Tools
# --------------------------------------------------
@p.tool
async def get_upcoming_slots(context: p.ToolContext) -> p.ToolResult:
    return p.ToolResult(
        data=["Monday 10 AM", "Tuesday 2 PM", "Wednesday 1 PM"]
    )


@p.tool
async def get_later_slots(context: p.ToolContext) -> p.ToolResult:
    return p.ToolResult(
        data=["November 3, 11:30 AM", "November 12, 3 PM"]
    )


@p.tool(consequential=True)
async def schedule_appointment(
    context: p.ToolContext, datetime: datetime
) -> p.ToolResult:
    return p.ToolResult(
        data=f"Appointment scheduled for {datetime}"
    )


@p.tool
async def get_lab_results(context: p.ToolContext) -> p.ToolResult:
    lab_results = await MY_DB.get_lab_results(context.customer_id)

    if lab_results is None:
        return p.ToolResult(data="No lab results found for this patient.")

    return p.ToolResult(
        data={
            "report": lab_results.report,
            "prognosis": lab_results.prognosis,
        }
    )

# --------------------------------------------------
# Journeys
# --------------------------------------------------
async def create_scheduling_journey(
    server: p.Server, agent: p.Agent
) -> p.Journey:

    journey = await agent.create_journey(
        title="Schedule an Appointment",
        description="Helps the patient find a time for their appointment.",
        conditions=["The patient wants to schedule an appointment"],
    )

    t0 = await journey.initial_state.transition_to(
        chat_state="Determine the reason for the visit"
    )

    t1 = await t0.target.transition_to(tool_state=get_upcoming_slots)

    t2 = await t1.target.transition_to(
        chat_state="List available times and ask which one works"
    )

    t3 = await t2.target.transition_to(
        chat_state="Confirm details before scheduling",
        condition="The patient picks a time",
    )

    t4 = await t3.target.transition_to(
        tool_state=schedule_appointment,
        condition="The patient confirms the details",
    )

    t5 = await t4.target.transition_to(
        chat_state="Confirm the appointment has been scheduled"
    )
    await t5.target.transition_to(state=p.END_JOURNEY)

    await journey.create_guideline(
        condition="The patient says their visit is urgent",
        action="Tell them to call the office immediately",
    )

    return journey


async def create_lab_results_journey(
    server: p.Server, agent: p.Agent
) -> p.Journey:

    journey = await agent.create_journey(
        title="Lab Results",
        description="Retrieves and explains lab results",
        conditions=["The patient wants to see their lab results"],
    )

    t0 = await journey.initial_state.transition_to(
        tool_state=get_lab_results
    )

    await t0.target.transition_to(
        chat_state="Results are not available yet. Try again later.",
        condition="The lab results could not be found",
    )

    await t0.target.transition_to(
        chat_state="Explain that the lab results are normal",
        condition="The lab results are good",
    )

    await t0.target.transition_to(
        chat_state="Advise patient to call the office for clarification",
        condition="The lab results are not good",
    )

    await journey.create_guideline(
        condition="The patient presses for medical conclusions",
        action="State you are not a doctor and advise calling the office",
    )

    return journey

# --------------------------------------------------
# Main (ONLY ONE)
# --------------------------------------------------
async def main() -> None:
    async with p.Server() as server:
        agent = await server.create_agent(
            name="Healthcare Agent",
            description="Empathetic and calming healthcare assistant",
        )

        await add_domain_glossary(agent)

        scheduling_journey = await create_scheduling_journey(server, agent)
        lab_results_journey = await create_lab_results_journey(server, agent)

        status_inquiry = await agent.create_observation(
            "The patient asks to follow up on their visit, but it's unclear how",
        )

        await status_inquiry.disambiguate(
            [scheduling_journey, lab_results_journey]
        )

        await agent.create_guideline(
            condition="The patient asks about insurance",
            action="List accepted insurance providers and advise calling the office",
            tools=[get_insurance_providers],
        )

        await agent.create_guideline(
            condition="The patient asks about hospital facilities, services, policies, procedures, or any information that might be in hospital documents",
            action="Search hospital documents for relevant information and provide a helpful answer based on the uploaded documents",
            tools=[document_guideline_tool],
        )

        await agent.create_guideline(
            condition="The patient asks a general hospital or healthcare question that you don't have a specific answer for",
            action="Check the hospital documents for relevant information to help answer the question",
            tools=[document_guideline_tool],
        )

        await agent.create_guideline(
            condition="The patient asks to talk to a human",
            action="Provide the office phone number",
        )

        await agent.create_guideline(
            condition="The patient asks something unrelated to healthcare",
            action="Politely decline off-topic requests",
        )

# --------------------------------------------------
# Entry point
# --------------------------------------------------
if __name__ == "__main__":
    asyncio.run(main())
