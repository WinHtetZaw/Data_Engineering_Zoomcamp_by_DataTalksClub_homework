Install packages
- uv init --python=3.13
- uv add click pandas psycopg[binary,pool] pyarrow sqlalchemy tqdm
- uv add --dev jupyter pgcli