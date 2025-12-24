import textwrap
import os
PROMPT1= """
    site:{site} email:{email} password:{password} 
    Under "Parking" select the "Demo lot"
    Under "Reports" run the "Occupancy Report"
    Finally, export the report
"""


def get_prompt():
    values = {
        "site": os.getenv("START_PAGE"),    
        "email": os.getenv("USER_EMAIL"),
        "password": os.getenv("USER_PASSWORD"),
    }
    return textwrap.dedent(PROMPT1).format(**values)

