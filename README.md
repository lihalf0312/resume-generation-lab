# Bilingual resume skill · 中英双语简历 skill

Windows bilingual preview (0.2.2-windows-preview) for Chinese and English employment resumes. The host assistant selects evidence and drafts from the user’s real background and target job description. The local runtime prepares requests, binds saved responses, renders a reviewable preview and reports what is still pending. No separate API key or paid API call is required.

This update adds the current public-safe layout and evidence review, including the 50%–100% last-line rule, role-specific project selection, and optional local Word/evidence checks. The existing deterministic text and native render pipeline is retained. The experimental scale-test runner, logs and personal samples are not part of this release.

## Install by giving the agent this repository address

> Please install the bilingual Windows test skill from this repository URL (default branch unless a ref is specified). Resolve the exact commit, verify the archive, check my local prerequisites and start with the fictional sample. Ask before installing dependencies or making extra paid calls.

> 请从这个仓库地址（没指定分支或标签时用默认分支）安装中英双语 Windows 测试版。先确认具体提交、核验压缩包并检查本机依赖，再用虚构样例验证。安装依赖或发起额外付费调用前先问我。

The agent follows [INSTALL.md](INSTALL.md) and [install-manifest.json](install-manifest.json), then reads [SKILL.md](skills/resume-generation-bilingual/SKILL.md) and follows the [first trial](TRIAL.md). Choose the manifest’s bilingual skill path, including when a repository has older English-only releases.

Windows document rendering requires desktop Microsoft Word, Python and the required local licensed fonts. The doctor checks local prerequisites without installing anything. Exact validation scope is in [VALIDATION.md](VALIDATION.md). Keep your source materials and output folders private and separate from this repository.

中文版及英文版可分别生成。请提供目标岗位、职位描述和真实经历。预览仍需核对事实、语言、版面和视觉证据，未通过的关卡会继续保留。安装说明与试用步骤见上方链接。
