# Render Docker 构建修复：tar 文件所有权

## 问题

Render 部署在 `waa-signer/build.sh` 解压 SpiderMonkey 依赖包时失败，日志包含：

```text
tar: ... Cannot change ownership to uid 197609, gid 197121: Invalid argument
tar: Exiting with failure status due to previous errors
Dockerfile:27
RUN chmod +x build.sh && ./build.sh
```

原因是依赖压缩包记录了打包机器上的 UID/GID，构建环境不能恢复这些所有权。

## 修复

在 Go、Zig、SpiderMonkey 三处 tar 解压命令中添加 GNU tar 参数 `--no-same-owner`。解压后的文件由当前构建用户拥有，不再尝试应用归档内的 UID/GID。

该修改只影响构建时依赖包的解压所有权，不修改运行时 Cookie、API Key、环境变量、Secret Files 或账号轮询逻辑。
