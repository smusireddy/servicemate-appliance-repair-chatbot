


from agent import react_agent

result = react_agent(
    user_request="Check warranty and book technician",
    customer_id="C0011",
    appliance_id="A1011",
    visit_date="2026-12-210"
)
from agent import (
    react_agent
)

print(
    react_agent(
        "Check warranty",
        appliance_id="A101"
    )
)
print(
    react_agent(
        "Check warranty",
        appliance_id="A101"
    )
)

print(
    react_agent(
        "Check warranty",
        appliance_id="A101"
    )
)
print(
    react_agent(
        "Check warranty",
        appliance_id="A101"
    )
)

print(
    react_agent(
        "Cancel visit",
        visit_id="V001"
    )
)

print(
    react_agent(
        "Show short memory"
    )
)

print(
    react_agent(
        "memory stats"
    )
)

print(
    react_agent(

        "What do you remember about me?",
        "C002"
    )
)
print(result)

from agent import confirm_action

result = confirm_action("yes")

print(result)
