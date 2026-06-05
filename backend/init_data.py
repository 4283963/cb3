from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine, Base
from app.models.member import Member
from app.models.commit import Commit
from app.models.jira_issue import JiraIssue
from app.models.sonar_bug import SonarBug
from datetime import datetime, timedelta
import random

Base.metadata.create_all(bind=engine)

MEMBER_NAMES = [
    ("张三", "zhangsan@example.com", "zhangsan"),
    ("李四", "lisi@example.com", "lisi"),
    ("王五", "wangwu@example.com", "wangwu"),
    ("赵六", "zhaoliu@example.com", "zhaoliu"),
    ("钱七", "qianqi@example.com", "qianqi"),
    ("孙八", "sunba@example.com", "sunba"),
    ("周九", "zhoujiu@example.com", "zhoujiu"),
    ("吴十", "wushi@example.com", "wushi"),
]

def init_members(db: Session):
    if db.query(Member).count() > 0:
        print("成员数据已存在，跳过初始化")
        return
    
    for name, email, username in MEMBER_NAMES:
        member = Member(
            name=name,
            email=email,
            gitlab_username=username,
            jira_username=name
        )
        db.add(member)
    db.commit()
    print(f"已初始化 {len(MEMBER_NAMES)} 个成员")


def init_commits(db: Session):
    if db.query(Commit).count() > 0:
        print("提交数据已存在，跳过初始化")
        return
    
    members = db.query(Member).all()
    commit_messages = [
        "feat: 新增用户登录功能",
        "fix: 修复订单列表分页问题",
        "refactor: 重构权限验证逻辑",
        "docs: 更新 API 文档",
        "test: 添加单元测试",
        "perf: 优化数据库查询性能",
        "chore: 更新依赖包版本",
        "style: 代码格式化",
    ]
    
    repositories = ["frontend-app", "backend-api", "common-library", "mobile-app"]
    branches = ["main", "develop", "feature/auth", "feature/payment", "bugfix/login"]
    
    commit_count = 0
    for member in members:
        num_commits = random.randint(20, 80)
        for _ in range(num_commits):
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            committed_at = datetime.now() - timedelta(days=days_ago, hours=hours_ago)
            
            additions = random.randint(10, 200)
            deletions = random.randint(5, 100)
            
            commit = Commit(
                commit_hash=f"{random.getrandbits(128):032x}",
                message=random.choice(commit_messages),
                author_name=member.name,
                author_email=member.email,
                additions=additions,
                deletions=deletions,
                total=additions + deletions,
                branch=random.choice(branches),
                repository=random.choice(repositories),
                committed_at=committed_at,
                member_id=member.id
            )
            db.add(commit)
            commit_count += 1
    
    db.commit()
    print(f"已初始化 {commit_count} 条提交记录")


def init_jira_issues(db: Session):
    if db.query(JiraIssue).count() > 0:
        print("Jira 数据已存在，跳过初始化")
        return
    
    members = db.query(Member).all()
    issue_titles = [
        "用户登录页面优化",
        "订单导出功能开发",
        "修复支付超时问题",
        "新增数据统计报表",
        "用户权限管理重构",
        "消息推送功能开发",
        "性能优化 - 首页加载",
        "移动端适配",
        "API 接口文档完善",
        "数据库索引优化",
    ]
    
    issue_types = ["Bug", "Story", "Task", "Sub-task"]
    statuses = ["To Do", "In Progress", "Done", "Resolved", "Closed"]
    priorities = ["Low", "Medium", "High", "Highest"]
    
    issue_count = 0
    for member in members:
        num_issues = random.randint(10, 30)
        for i in range(num_issues):
            status = random.choice(statuses)
            days_ago = random.randint(0, 30)
            created_at = datetime.now() - timedelta(days=days_ago)
            
            resolved_at = None
            if status in ["Done", "Resolved", "Closed"]:
                resolved_at = created_at + timedelta(days=random.randint(1, 7))
            
            issue = JiraIssue(
                issue_key=f"DEV-{issue_count + 1000}",
                title=random.choice(issue_titles),
                issue_type=random.choice(issue_types),
                status=status,
                assignee_name=member.name,
                assignee_email=member.email,
                priority=random.choice(priorities),
                story_points=random.randint(1, 13) if status in ["Done", "Resolved", "Closed"] else 0,
                member_id=member.id,
                resolved_at=resolved_at,
                created_at=created_at
            )
            db.add(issue)
            issue_count += 1
    
    db.commit()
    print(f"已初始化 {issue_count} 条 Jira 任务")


def init_sonar_bugs(db: Session):
    if db.query(SonarBug).count() > 0:
        print("SonarQube 数据已存在，跳过初始化")
        return
    
    members = db.query(Member).all()
    bug_messages = [
        "NullPointerException 可能发生",
        "SQL 注入风险",
        "未处理的异常",
        "代码重复率过高",
        "魔法数值应该定义为常量",
        "方法复杂度超标",
        "缺少单元测试",
        "参数校验不完整",
    ]
    
    severities = ["MINOR", "MAJOR", "CRITICAL", "BLOCKER"]
    projects = ["frontend-app", "backend-api", "common-library"]
    bug_types = ["BUG", "CODE_SMELL", "VULNERABILITY"]
    
    bug_count = 0
    for member in members:
        num_bugs = random.randint(2, 15)
        for _ in range(num_bugs):
            days_ago = random.randint(0, 30)
            created_at = datetime.now() - timedelta(days=days_ago)
            
            status = random.choice(["OPEN", "RESOLVED", "REOPENED"])
            resolved_at = None
            if status == "RESOLVED":
                resolved_at = created_at + timedelta(days=random.randint(1, 5))
            
            bug = SonarBug(
                bug_key=f"SONAR-{bug_count + 1000}",
                message=random.choice(bug_messages),
                severity=random.choice(severities),
                component=f"src/main/java/com/example/{random.choice(['controller', 'service', 'dao', 'utils'])}/Example.java",
                author=member.name,
                status=status,
                project=random.choice(projects),
                bug_type=random.choice(bug_types),
                line=random.randint(1, 200),
                member_id=member.id,
                created_at=created_at,
                resolved_at=resolved_at
            )
            db.add(bug)
            bug_count += 1
    
    db.commit()
    print(f"已初始化 {bug_count} 条 SonarQube Bug 记录")


def main():
    db = SessionLocal()
    try:
        init_members(db)
        init_commits(db)
        init_jira_issues(db)
        init_sonar_bugs(db)
        print("所有数据初始化完成！")
    finally:
        db.close()


if __name__ == "__main__":
    main()
