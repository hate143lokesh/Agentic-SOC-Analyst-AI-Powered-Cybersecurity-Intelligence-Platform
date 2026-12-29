from langchain_core.documents import Document


def load_sample_documents():

    documents = [

        Document(
            page_content="""
            MITRE ATT&CK Technique T1110: Brute Force.

            Adversaries may use brute force techniques
            to gain access to accounts.

            Detection:
            Monitor repeated authentication failures,
            unusual login patterns and successful logins
            following multiple failures.
            """,
            metadata={
                "source": "MITRE ATT&CK",
                "technique_id": "T1110",
                "category": "credential_access"
            }
        ),

        Document(
            page_content="""
            SOC Investigation Playbook: Suspicious Login.

            1. Examine failed login attempts.
            2. Identify the source IP address.
            3. Check IP reputation.
            4. Review successful authentication events.
            5. Investigate unusual account activity.
            6. Document findings and recommendations.
            """,
            metadata={
                "source": "SOC Playbook",
                "category": "investigation"
            }
        )
    ]

    return documents