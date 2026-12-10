


from agent import react_agent

result = react_agent(
    user_request="Check warranty and book technician",
    customer_id="C0011",
    appliance_id="A1011",
    visit_date="2026-12-210"
)

print(result)

from agent import confirm_action

result = confirm_action("yes")

print(result)