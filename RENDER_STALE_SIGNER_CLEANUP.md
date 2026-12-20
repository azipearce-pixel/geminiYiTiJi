# Render 构建修复：清理残留的旧版 waa-signer 文件

## 根因

本次 Render 日志中的 `go build` 正在编译旧版 `waa-signer` 文件。这些文件在新版上游中已经被替换/删除，但通过 GitHub 网页覆盖上传源码时，仓库中未出现在新 ZIP 里的旧文件不会自动删除。与此同时，新版 `go.mod` 已移除旧实现所需的依赖，因此触发 `no required module provides package`。

## 本次修复

Dockerfile 在运行 `waa-signer/build.sh` 前先执行 `rm -f`，自动清除 11 个已被新版实现替代的残留文件。即使 GitHub 仓库里还留着它们，Docker 构建阶段也会先清理，不需要你手动逐个删除。

清理路径（相对于 `waa-signer/`）：

```text
internal/aistudio/runtime_go.go
internal/aistudio/transport_http3.go
internal/aistudio/transport_http3_conn.go
internal/aistudio/transport_http3_stream.go
internal/aistudio/transport_qpack.go
internal/aistudio/transport_quic.go
internal/camoufoxnative/fingerprint.go
internal/waa/firefox152.json.gz
internal/waa/mozjs/mozjs.cpp
internal/waa/mozjs/mozjs.go
internal/waa/runtime.go
```

## 更新方法

将本包中的 `Dockerfile` 覆盖 GitHub 仓库根目录的同名文件并提交。其他 Render 环境变量和 Secret Files 不需要修改。
