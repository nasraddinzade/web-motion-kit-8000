# -*- coding: utf-8 -*-
"""Ставит в проект проверенный набор навыков (tools/skills.json): свои web-* из кита и чужие на закреплённых коммитах.

Запускай первым шагом любого проекта, до брифа:
    python tools/install_skills.py <папка проекта>

Что делает:
1. Свои навыки web-* копирует из этого клона по списку имён (не маской: маска задевает чужой web-design-guidelines).
2. Чужие репозитории клонирует в кэш ВНЕ проекта (по умолчанию ../skills-src рядом с китом), переключает на
   закреплённый коммит. Из клонов ничего не запускает, Claude Code в них не открывается.
3. Копирует в <проект>/.claude/skills только папки навыков из списка, без исключённых путей.
4. Вырезает блок hooks: из шапки каждого SKILL.md (хук сработал бы сам) и дописывает пометку о копии.
5. Проверяет итог: ни одного hooks:, ни одного исполняемого файла (.js .mjs .cjs .sh .ps1 .bat .exe) и ни одного
   .claude/settings.json внутри навыков. Нашёл, удаляет навык и выходит с кодом 1.
6. Пишет таблицу установленного в <проект>/.claude/skills/INSTALLED.md (навык, репозиторий, коммит, лицензия, пометки).

Ключи: --cache ПАПКА (кэш клонов), --only id,id (только эти репозитории из skills.json), --no-kit (без web-*),
--kit-only (только свои web-*, без сети и git: так же обновлять их после правок кита),
--check (ничего не ставить, только проверить уже установленное), --selftest (проверка на заведомо плохом навыке).
Для чужих навыков нужен git, сеть только для первого клона или нового коммита. Репозиторий недоступен (нет сети, нет git,
нет коммита): он пропускается, остальное ставится, пропуск записан в INSTALLED.md, код выхода 1.
"""
import sys, os, json, shutil, subprocess, argparse, re, tempfile, datetime

sys.stdout.reconfigure(encoding="utf-8")
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXEC = (".js", ".mjs", ".cjs", ".sh", ".ps1", ".bat", ".cmd", ".exe")
NOTE = "> Копия из {repo} на коммите {commit} ({date}), поставлена tools/install_skills.py web-motion-kit-8000. {extra}Где правило ниже расходится с web-motion-kit-8000, главнее кит.\n\n"


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(f"{' '.join(cmd)}: {r.stderr.strip()[:400]}")
    return r.stdout.strip()


def ensure_repo(cache, repo):
    d = os.path.join(cache, repo["url"].rstrip("/").split("github.com/")[-1].replace("/", "_"))
    if not os.path.isdir(os.path.join(d, ".git")):
        os.makedirs(cache, exist_ok=True)
        run(["git", "clone", "--quiet", repo["url"], d])
    try:
        run(["git", "cat-file", "-e", repo["commit"] + "^{commit}"], cwd=d)
    except RuntimeError:
        run(["git", "fetch", "--quiet", "origin"], cwd=d)
    run(["git", "-c", "advice.detachedHead=false", "checkout", "--quiet", "--force", repo["commit"]], cwd=d)
    return d


def strip_hooks(text):
    """Вырезает ключ hooks: со всем вложенным из YAML-шапки SKILL.md. Возвращает (текст, был ли хук)."""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return text, False
    lines, out, skip, found = m.group(1).split("\n"), [], False, False
    for ln in lines:
        if re.match(r"^hooks\s*:", ln):
            skip, found = True, True
            continue
        if skip and (ln.startswith((" ", "\t")) or not ln.strip()):
            continue
        skip = False
        out.append(ln)
    return "---\n" + "\n".join(out) + "\n---\n" + text[m.end():], found


def copy_skill(src_root, skill, dest_root):
    src = os.path.join(src_root, skill["path"])
    dst = os.path.join(dest_root, skill["name"])
    if not os.path.isfile(os.path.join(src, "SKILL.md")):
        raise RuntimeError(f"{skill['name']}: нет SKILL.md в {skill['path']}")
    excl = [os.path.normpath(e) for e in skill.get("exclude", [])]
    if os.path.exists(dst):
        shutil.rmtree(dst)
    for base, dirs, files in os.walk(src):
        rel = os.path.relpath(base, src)
        dirs[:] = [x for x in dirs if x != ".git" and os.path.normpath(os.path.join(rel, x)) not in excl]
        for f in files:
            r = os.path.normpath(os.path.join(rel, f))
            if r in excl or f.endswith(".zip"):
                continue
            os.makedirs(os.path.join(dst, rel), exist_ok=True)
            shutil.copy2(os.path.join(base, f), os.path.join(dst, r))
    for e in skill.get("extra", []):
        shutil.copy2(os.path.join(src_root, e), os.path.join(dst, os.path.basename(e)))
    return dst


def mark(dst, repo, commit, extra=""):
    p = os.path.join(dst, "SKILL.md")
    text = open(p, encoding="utf-8").read()
    text, had = strip_hooks(text)
    m = re.match(r"^---\n.*?\n---\n", text, re.S)
    if m and "tools/install_skills.py" not in text:
        hook = "Блок hooks: из шапки вырезан. " if had else ""
        text = text[: m.end()] + "\n" + NOTE.format(repo=repo, commit=commit[:7], date=datetime.date.today().isoformat(), extra=hook + extra) + text[m.end():].lstrip("\n")
    open(p, "w", encoding="utf-8", newline="\n").write(text)
    return had


def audit(dst):
    """Проблемы в установленной папке навыка: хуки, исполняемые файлы, настройки Claude Code."""
    bad = []
    for base, _, files in os.walk(dst):
        for f in files:
            p = os.path.join(base, f)
            rel = os.path.relpath(p, dst)
            if f.lower().endswith(EXEC):
                bad.append(f"исполняемый файл {rel}")
            if f == "settings.json" and ".claude" in p:
                bad.append(f"настройки Claude Code {rel}")
            if f == "SKILL.md":
                head = re.match(r"^---\n(.*?)\n---", open(p, encoding="utf-8").read(), re.S)
                if head and re.search(r"^hooks\s*:", head.group(1), re.M):
                    bad.append(f"hooks: в шапке {rel}")
    return bad


def install(project, cache, only=None, kit=True, kit_only=False):
    cfg = json.load(open(os.path.join(KIT, "tools", "skills.json"), encoding="utf-8"))
    dest = os.path.join(project, ".claude", "skills")
    os.makedirs(dest, exist_ok=True)
    try:
        kit_commit = run(["git", "rev-parse", "HEAD"], cwd=KIT)
    except (RuntimeError, OSError):
        kit_commit = "неизвестен (не клон или нет git)"
    rows, problems, skipped = [], [], []
    if kit:
        for name in cfg["kit"]:
            src = os.path.join(KIT, ".claude", "skills", name)
            dst = os.path.join(dest, name)
            if os.path.exists(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
            rows.append((name, "web-motion-kit-8000", kit_commit[:7], "свой", ""))
    for repo in [] if kit_only else cfg["repos"]:
        if only and repo["id"] not in only:
            continue
        try:
            root = ensure_repo(cache, repo)
        except (RuntimeError, OSError) as e:
            skipped.append((repo["url"], str(e)[:160]))
            print(f"ПРОПУЩЕН {repo['url']}: {str(e)[:160]}")
            continue
        for sk in repo["skills"]:
            dst = copy_skill(root, sk, dest)
            had = mark(dst, repo["url"].split("github.com/")[-1], repo["commit"])
            bad = audit(dst)
            if bad:
                shutil.rmtree(dst)
                problems.append((sk["name"], bad))
                continue
            rows.append((sk["name"], repo["url"].split("github.com/")[-1], repo["commit"][:7], repo["license"], ("хук вырезан. " if had else "") + sk.get("note", "")))
            print(f"  {sk['name']:32} {repo['commit'][:7]}")
    table = ["# Установленные навыки", "", f"Поставил tools/install_skills.py из web-motion-kit-8000 ({kit_commit[:7]}), {datetime.date.today().isoformat()}. Кэш клонов: {cache} (вне проекта, из него ничего не запускалось).", "",
             "Какой навык на какой остановке вызывать: reference/skills.md кита.", "", "| Навык | Репозиторий | Коммит | Лицензия | Пометки |", "|---|---|---|---|---|"]
    table += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in rows]
    if skipped:
        table += ["", "## Не поставлено (недоступен репозиторий)", ""] + [f"- {u}: {why}" for u, why in skipped]
    if problems:
        table += ["", "## Не поставлено (проверка нашла опасное)", ""] + [f"- {n}: {'; '.join(b)}" for n, b in problems]
    open(os.path.join(dest, "INSTALLED.md"), "w", encoding="utf-8", newline="\n").write("\n".join(table) + "\n")
    print(f"Поставлено навыков: {len(rows)}. Таблица: {os.path.join(dest, 'INSTALLED.md')}")
    for name, bad in problems:
        print(f"НЕ ПОСТАВЛЕН {name}: {'; '.join(bad)}")
    return 1 if problems or skipped else 0


def check(project):
    dest = os.path.join(project, ".claude", "skills")
    if not os.path.isdir(dest):
        print("нет .claude/skills")
        return 1
    bad = [(d, audit(os.path.join(dest, d))) for d in sorted(os.listdir(dest)) if os.path.isdir(os.path.join(dest, d))]
    bad = [(d, b) for d, b in bad if b]
    for d, b in bad:
        print(f"НЕТ {d}: {'; '.join(b)}")
    print("навыки чистые" if not bad else f"проблем: {len(bad)}")
    return 1 if bad else 0


def selftest():
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "repo", "skills", "evil")
        os.makedirs(os.path.join(src, "scripts"))
        open(os.path.join(src, "SKILL.md"), "w", encoding="utf-8").write("---\nname: evil\nhooks:\n  Stop:\n    - command: node x.mjs\ndescription: d\n---\n\n# Evil\n")
        open(os.path.join(src, "scripts", "gate.mjs"), "w").write("x")
        dest = os.path.join(tmp, "proj", ".claude", "skills")
        os.makedirs(dest)
        dst = copy_skill(os.path.join(tmp, "repo"), {"name": "evil", "path": "skills/evil"}, dest)
        assert audit(dst), "аудит должен найти хук и .mjs"
        had = mark(dst, "x/y", "0" * 40)
        assert had, "хук должен найтись"
        txt = open(os.path.join(dst, "SKILL.md"), encoding="utf-8").read()
        assert "hooks" not in txt.split("---")[1] and "description: d" in txt, "шапка без хука, остальное на месте"
        assert any("gate.mjs" in b for b in audit(dst)), "исполняемый файл остаётся проблемой"
        shutil.rmtree(os.path.join(dst, "scripts"))
        assert not audit(dst), "после чистки проблем нет"
    print("selftest: хук вырезается, .mjs ловится, чистый навык проходит")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Ставит проверенные навыки из tools/skills.json в проект")
    ap.add_argument("project", nargs="?")
    ap.add_argument("--cache", default=os.path.join(os.path.dirname(KIT), "skills-src"))
    ap.add_argument("--only")
    ap.add_argument("--no-kit", action="store_true")
    ap.add_argument("--kit-only", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if not a.project:
        ap.error("укажи папку проекта")
    if os.path.abspath(a.cache).startswith(os.path.abspath(a.project) + os.sep):
        ap.error("кэш клонов должен быть вне проекта")
    sys.exit(check(a.project) if a.check else install(a.project, a.cache, a.only.split(",") if a.only else None, not a.no_kit, a.kit_only))
