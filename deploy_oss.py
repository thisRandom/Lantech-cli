import os
import oss2
from oss2.credentials import StaticCredentialsProvider

# --- 配置参数 ---
# 密钥从环境变量读取，不写进文件（避免推到公开仓库泄露）
#   PowerShell:  $env:OSS_KEY_ID = "..." ; $env:OSS_KEY_SECRET = "..."
ACCESS_KEY_ID = os.environ.get('OSS_KEY_ID', '')
ACCESS_KEY_SECRET = os.environ.get('OSS_KEY_SECRET', '')

ENDPOINT = 'oss-cn-beijing.aliyuncs.com'  # 和图片 bucket 同地域
BUCKET_NAME = 'lantech'  # 图片/CLI 共用 bucket

# 要上传的本地包
LOCAL_TGZ = './lantech-cli.tgz'
# OSS 上的目标路径（cli/ 目录下，对应 https://cli.lantech.top/lantech-cli.tgz）
OSS_TGZ_KEY = 'cli/lantech-cli.tgz'

# Skill 文件：随每个版本同步上传到 OSS，作为 postinstall 失败时的手动 fallback
LOCAL_SKILL = './skills/lantech-cli/SKILL.md'
OSS_SKILL_KEY = 'cli/SKILL.md'

# 初始化
auth = oss2.ProviderAuth(StaticCredentialsProvider(ACCESS_KEY_ID, ACCESS_KEY_SECRET))
bucket = oss2.Bucket(auth, ENDPOINT, BUCKET_NAME)


def delete_if_exists(key):
    """删除 OSS 上已存在的旧文件"""
    if bucket.object_exists(key):
        print(f"正在删除旧文件: {key} ...")
        bucket.delete_object(key)
        print("删除完成。")
    else:
        print(f"OSS 上不存在 {key}，跳过删除。")


def upload_file(local_path, key, cache_control='no-cache'):
    """上传文件到 OSS"""
    print(f"开始上传 {local_path} -> {key} ...")
    headers = {'Cache-Control': cache_control}
    with open(local_path, 'rb') as fileobj:
        bucket.put_object(key, fileobj, headers=headers)
    print(f"--- 上传成功！https://oss.lantech.top/{key} ---")


if __name__ == '__main__':
    if not ACCESS_KEY_ID or not ACCESS_KEY_SECRET:
        print("错误: 未设置密钥环境变量 OSS_KEY_ID / OSS_KEY_SECRET")
        raise SystemExit(1)

    # 1. CLI 包
    if not os.path.exists(LOCAL_TGZ):
        print(f"错误: 找不到本地包 {LOCAL_TGZ}，请先执行 npm pack 并重命名为 lantech-cli.tgz")
        raise SystemExit(1)
    delete_if_exists(OSS_TGZ_KEY)
    upload_file(LOCAL_TGZ, OSS_TGZ_KEY)
    print()

    # 2. Skill 文件（fallback URL，postinstall 跑不起来时用）
    if not os.path.exists(LOCAL_SKILL):
        print(f"警告: 找不到本地 skill {LOCAL_SKILL}，跳过 skill 上传")
    else:
        delete_if_exists(OSS_SKILL_KEY)
        upload_file(LOCAL_SKILL, OSS_SKILL_KEY)
