from agent import (
    react_agent,
    confirm_action
)

from validators.validations import (
    validate_customer_login
)
while True:
    customer_id = input(
        "Customer ID: "
    )
    customer_id = (
        customer_id.strip().upper()
    )

    phone_number = input(
        "Phone Number: "
    )

    login = validate_customer_login(
        customer_id,
        phone_number
    )

    if not login:
        print(
            "\nInvalid Customer ID or Phone Number."
        )

    else:  

        current_session = {
            "customer_id": customer_id,
            "phone_number": phone_number
        }

        print(
            "\nLogin successful."
        )

        while True:

            user_input = input("\nYou: ")

            if user_input.lower() == "exit":
                break

            response = react_agent(
                user_request=user_input,
                customer_id=customer_id
            )

            if (response == "LOGOUT"):

                print(
                    "\nLogged out successfully."
                )
                break

            print(
                "\nAgent:",
                response
            )

            if "Would you like me to confirm" in response:

                confirmation = input(
                    "\nConfirm (yes/no): "
                )

                print(
                    confirm_action(customer_id,
                        confirmation
                    )
                )

exit()