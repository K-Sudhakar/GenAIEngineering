# Campus Capstone

This lesson uses the supplied reference's Microsoft Agent Framework client, agent, Python tool and session pattern. From this folder:

```powershell
python framework_app.py --prompt "Use retrieve_college_evidence and classify_helpdesk_request: What is the attendance requirement?"
```

Install `pip install -r ../requirements.txt`. Start the tool-capable server in `C:\Repo\AgentFrameWork\Customized\02-explore-agentic-frameworks\SystemIQ_Colab.ipynb`, then copy `../.env.example` to `../.env` and enter its URL, model and key. Keep the Colab runtime active. Alternatively set environment variables. Do not commit secrets. The text-only lesson 01 server does not support tool calling.

Open `lesson.ipynb` from this folder and run cells in order. The shared runtime is in the parent folder. Framework tools execute locally. Sample policies are fictional; the knowledge tool uses keyword search. Helpdesk approval is simulated and no messages are sent. Week 5 uses sequential specialist agents, and does not execute generated code. Review model outputs. The original `app.py` is an offline demo.
