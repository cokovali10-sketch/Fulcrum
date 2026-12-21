from fulcrum.intelligence.context_engine import ContextEngine
from fulcrum.intelligence.incremental import IncrementalIndexer
from fulcrum.memory_sqlite import SqliteMemory
from fulcrum.registry import FulcrumRegistry, SkillSpec
from fulcrum.skills.engine import SkillRecommender, validate_skill


def test_skill_validation_and_recommender():
    reg = FulcrumRegistry()
    s1 = SkillSpec(name="security-audit", description="Audit auth and injection", category="security", tags=("auth", "xss"))
    s2 = SkillSpec(name="ui-design", description="Design React components", category="frontend", tags=("react",))
    reg.register_skill(s1)
    reg.register_skill(s2)

    assert validate_skill(s1) == []
    recs = SkillRecommender(reg).recommend("audit auth security", limit=2)
    assert recs[0].skill.name == "security-audit"


def test_incremental_indexer_caches_and_detects_changes(tmp_path):
    f = tmp_path / "app.py"
    f.write_text("def alpha():\n    return 1\n", encoding="utf-8")

    idx = IncrementalIndexer(tmp_path)
    reindexed, removed = idx.update()
    assert reindexed == 1 and removed == 0
    assert len(idx.find_symbol("alpha")) == 1

    # Second run without changes should reindex 0 files
    reindexed2, _ = idx.update()
    assert reindexed2 == 0

    # Delete file
    f.unlink()
    _, removed2 = idx.update()
    assert removed2 == 1
    assert idx.find_symbol("alpha") == []


def test_context_engine_budget_and_explainability(tmp_path):
    (tmp_path / "auth.py").write_text("def verify_token():\n    pass\n", encoding="utf-8")
    reg = FulcrumRegistry()
    reg.register_skill(SkillSpec(name="auth-audit", description="Verify token auth", category="security", tags=("token",)))

    engine = ContextEngine(reg, IncrementalIndexer(tmp_path))
    pkg = engine.build_context("verify_token auth", token_budget=500)
    assert any("auth-audit" in s for s in pkg.skills)
    assert any("verify_token" in s for s in pkg.symbols)
    assert len(pkg.explanations) >= 2


def test_sqlite_memory_fts5(tmp_path):
    mem = SqliteMemory(tmp_path / "mem.db")
    mem.remember("nex-arch", "NEX uses zero-dependency Rust crates", namespace="nex", tags="rust,compiler", importance=0.9)
    hits = mem.search("Rust", namespace="nex")
    assert len(hits) == 1
    assert hits[0].key == "nex-arch"
    mem.close()
