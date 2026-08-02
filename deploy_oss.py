import json
import os
import oss2
from oss2.credentials import StaticCredentialsProvider

# --- Configuration ---
# Credentials are read from environment variables (never committed to the repo):
#   PowerShell:  $env:OSS_KEY_ID = "..." ; $env:OSS_KEY_SECRET = "..."
ACCESS_KEY_ID = os.environ.get('OSS_KEY_ID', '')
ACCESS_KEY_SECRET = os.environ.get('OSS_KEY_SECRET', '')

ENDPOINT = 'oss-cn-beijing.aliyuncs.com'
BUCKET_NAME = 'lantech'

# Version comes from package.json. URL embeds the version so each release has a
# unique URL and never collides with the CDN's previous cached copy.
with open('./package.json', 'r', encoding='utf-8') as f:
    VERSION = json.load(f)['version']

# CLI tarball
LOCAL_TGZ = f'./lantech-cli-{VERSION}.tgz'
OSS_TGZ_PREFIX = 'cli/lantech-cli-'
OSS_TGZ_KEY = f'cli/lantech-cli-{VERSION}.tgz'
# Legacy flat name (pre-1.0.7) — clean it up on every release
LEGACY_TGZ_KEY = 'cli/lantech-cli.tgz'

# Skill file (fallback URL, used only when postinstall fails)
LOCAL_SKILL = './skills/lantech-cli/SKILL.md'
OSS_SKILL_PREFIX = 'cli/SKILL-'
OSS_SKILL_KEY = f'cli/SKILL-{VERSION}.md'
LEGACY_SKILL_KEY = 'cli/SKILL.md'

# Init
auth = oss2.ProviderAuth(StaticCredentialsProvider(ACCESS_KEY_ID, ACCESS_KEY_SECRET))
bucket = oss2.Bucket(auth, ENDPOINT, BUCKET_NAME)


def list_keys_with_prefix(prefix):
    """List all object keys under a prefix."""
    return [obj.key for obj in oss2.ObjectIterator(bucket, prefix=prefix)]


def delete_keys(keys):
    """Batch delete OSS objects (used to wipe old versions before each release)."""
    if not keys:
        return
    print(f"Removing {len(keys)} old object(s):")
    for k in keys:
        print(f"  - {k}")
    bucket.batch_delete_objects(keys)
    print("Done.")


def upload_file(local_path, key):
    """Upload a local file to OSS."""
    print(f"Uploading {local_path} -> {key} ...")
    with open(local_path, 'rb') as fileobj:
        bucket.put_object(key, fileobj)
    print(f"--- OK: https://oss.lantech.top/{key} ---")


if __name__ == '__main__':
    if not ACCESS_KEY_ID or not ACCESS_KEY_SECRET:
        print("Error: OSS_KEY_ID / OSS_KEY_SECRET env vars not set.")
        raise SystemExit(1)

    print(f"=== Releasing lantech-cli v{VERSION} ===\n")

    # 1. CLI tarball: wipe old versions + legacy flat name, upload new
    if not os.path.exists(LOCAL_TGZ):
        print(f"Error: {LOCAL_TGZ} not found. Run `npm pack` first (output is already lantech-cli-{VERSION}.tgz — do NOT rename).")
        raise SystemExit(1)

    to_delete = []
    if bucket.object_exists(LEGACY_TGZ_KEY):
        to_delete.append(LEGACY_TGZ_KEY)
    to_delete += [k for k in list_keys_with_prefix(OSS_TGZ_PREFIX) if k != OSS_TGZ_KEY]
    delete_keys(to_delete)
    if to_delete:
        print()

    upload_file(LOCAL_TGZ, OSS_TGZ_KEY)
    print()

    # 2. Skill file: wipe old SKILL-* versions + legacy SKILL.md, upload new
    if not os.path.exists(LOCAL_SKILL):
        print(f"Warning: {LOCAL_SKILL} not found, skipping skill upload.")
    else:
        to_delete = []
        if bucket.object_exists(LEGACY_SKILL_KEY):
            to_delete.append(LEGACY_SKILL_KEY)
        to_delete += [k for k in list_keys_with_prefix(OSS_SKILL_PREFIX) if k != OSS_SKILL_KEY]
        delete_keys(to_delete)
        if to_delete:
            print()

        upload_file(LOCAL_SKILL, OSS_SKILL_KEY)
        print()
        print(f"Fallback skill URL (if postinstall fails): https://oss.lantech.top/{OSS_SKILL_KEY}")
