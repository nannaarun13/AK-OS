AK OS
=======

AK OS is a personal, cloud-connected intelligent AI operating ecosystem designed to unify devices, automate digital life, enhance creativity, assist productivity, and provide a futuristic human–AI interaction through one continuously evolving AI brain.

Vision
------

One intelligent AI system connected to laptop, desktop, mobile, cloud, automation, creativity, security, communication, and real-world task execution.

Main Goals
----------
- One AI Brain that can listen, think, learn, remember, respond, automate, create, control devices, connect systems and execute commands.
- Provide a unified memory, intelligence core, and command center across devices.

Repository Layout
-----------------
- This folder contains the FastAPI backend and core AI integrations.
- Other modules: `ai/`, `core/`, `vision/`, `voice/` contain adapters and agents.

Getting started (local, WSL)
-----------------------------
See `RUNNING.md` for step-by-step local run instructions, WSL tips, and troubleshooting.

Primary API entrypoint
----------------------
- Backend app: `run:app`
- Default port: `7002`
- Main routes: `/`, `/health`, `/dashboard`, `/chat`, `/ask`, `/memory`, `/ui`

Optional companion services
---------------------------
- Mobile bridge: `mobile_api:app`
- Cloud memory bridge: `cloud_server:app`
- Voice listener: `voice_listener.py`

Contributing
------------
This project is actively evolving. If you'd like help implementing features, improving deployment, or adding multi-device sync, open issues or propose changes.
