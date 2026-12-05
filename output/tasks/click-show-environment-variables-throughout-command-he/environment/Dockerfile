# click at its base commit, set up as recipes/click.toml says. Written by task-factory.
FROM python:3.12-slim
RUN command -v git >/dev/null 2>&1 || (apt-get update && apt-get install -y --no-install-recommends git ca-certificates && rm -rf /var/lib/apt/lists/*)
WORKDIR /app
RUN git init -q . && git fetch -q --depth 1 https://github.com/pallets/click 57292a92a56908efe3fd1e5bfaaea4a658181aa8 && git -c advice.detachedHead=false checkout -q FETCH_HEAD && git config --global --add safe.directory '*'
RUN apt-get update && apt-get install -y --no-install-recommends less && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir -e . pytest
CMD ["/bin/bash"]
