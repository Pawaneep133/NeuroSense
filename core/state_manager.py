# This is the actual script which will be managing the thing such as states  of the l
class StateManagerUser:
    def __init__(self):
        self.state = "NORMAL"  # setting default states "NORMAL"

    def update_state(self, new_state):
        # Update the state only if the new state is different from the current one
        if new_state != self.state:
            self.state = new_state  # Assgning  the new state

    def get_state(self):
        return self.state  # Return the current state