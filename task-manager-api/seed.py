"""Script para popular o banco com dados iniciais."""
from datetime import timedelta
from sqlalchemy import delete, func

from app import create_app
from config.constants import (
    TASK_STATUS_CANCELLED,
    TASK_STATUS_DONE,
    TASK_STATUS_IN_PROGRESS,
    TASK_STATUS_PENDING,
    USER_ROLE_ADMIN,
    USER_ROLE_MANAGER,
    USER_ROLE_USER,
)
from database import db
from models.category import Category
from models.task import Task
from models.user import User
from utils.helpers import utc_now


def seed_data(app=None):
    """Reset and populate the database with sample users, categories, and tasks."""
    application = app or create_app()
    now = utc_now()

    with application.app_context():
        db.session.execute(delete(Task))
        db.session.execute(delete(User))
        db.session.execute(delete(Category))
        db.session.commit()

        admin_user = User(
            name='João Silva',
            email='joao@email.com',
            role=USER_ROLE_ADMIN,
        )
        admin_user.set_password('1234')

        regular_user = User(
            name='Maria Santos',
            email='maria@email.com',
            role=USER_ROLE_USER,
        )
        regular_user.set_password('abcd')

        manager_user = User(
            name='Pedro Oliveira',
            email='pedro@email.com',
            role=USER_ROLE_MANAGER,
        )
        manager_user.set_password('pass')

        db.session.add_all([admin_user, regular_user, manager_user])
        db.session.commit()

        backend_category = Category(
            name='Backend',
            description='Tarefas de backend',
            color='#3498db',
        )
        frontend_category = Category(
            name='Frontend',
            description='Tarefas de frontend',
            color='#2ecc71',
        )
        devops_category = Category(
            name='DevOps',
            description='Tarefas de infraestrutura',
            color='#e74c3c',
        )
        bug_category = Category(
            name='Bug',
            description='Correção de bugs',
            color='#e67e22',
        )

        db.session.add_all([
            backend_category,
            frontend_category,
            devops_category,
            bug_category,
        ])
        db.session.commit()

        tasks_seed = [
            {
                'title': 'Implementar autenticação JWT',
                'description': 'Adicionar autenticação real com JWT',
                'status': TASK_STATUS_PENDING,
                'priority': 1,
                'user_id': admin_user.id,
                'category_id': backend_category.id,
                'due_date': now - timedelta(days=3),
            },
            {
                'title': 'Criar tela de login',
                'description': 'Tela de login responsiva',
                'status': TASK_STATUS_IN_PROGRESS,
                'priority': 2,
                'user_id': regular_user.id,
                'category_id': frontend_category.id,
                'due_date': now + timedelta(days=5),
            },
            {
                'title': 'Configurar CI/CD',
                'description': 'Pipeline com GitHub Actions',
                'status': TASK_STATUS_DONE,
                'priority': 2,
                'user_id': manager_user.id,
                'category_id': devops_category.id,
                'tags': 'devops,ci,github',
            },
            {
                'title': 'Corrigir bug no filtro de busca',
                'description': 'Filtro não funciona com caracteres especiais',
                'status': TASK_STATUS_PENDING,
                'priority': 1,
                'user_id': admin_user.id,
                'category_id': bug_category.id,
                'due_date': now - timedelta(days=1),
            },
            {
                'title': 'Adicionar paginação na API',
                'description': 'Endpoints retornam todos os registros',
                'status': TASK_STATUS_PENDING,
                'priority': 3,
                'user_id': admin_user.id,
                'category_id': backend_category.id,
                'due_date': now + timedelta(days=10),
            },
            {
                'title': 'Escrever testes unitários',
                'description': 'Cobertura mínima de 80%',
                'status': TASK_STATUS_PENDING,
                'priority': 2,
                'user_id': regular_user.id,
                'category_id': backend_category.id,
            },
            {
                'title': 'Documentar API com Swagger',
                'description': 'Gerar documentação automática',
                'status': TASK_STATUS_CANCELLED,
                'priority': 4,
                'user_id': manager_user.id,
                'category_id': backend_category.id,
            },
            {
                'title': 'Refatorar models',
                'description': 'Melhorar organização dos models',
                'status': TASK_STATUS_IN_PROGRESS,
                'priority': 3,
                'user_id': regular_user.id,
                'category_id': backend_category.id,
                'tags': 'refactor,tech-debt',
            },
            {
                'title': 'Configurar monitoramento',
                'description': 'Prometheus + Grafana',
                'status': TASK_STATUS_PENDING,
                'priority': 4,
                'user_id': manager_user.id,
                'category_id': devops_category.id,
                'due_date': now + timedelta(days=20),
            },
            {
                'title': 'Melhorar validações de input',
                'description': 'Usar marshmallow ou pydantic',
                'status': TASK_STATUS_PENDING,
                'priority': 3,
                'user_id': admin_user.id,
                'category_id': backend_category.id,
                'tags': 'improvement,validation',
            },
        ]

        seed_tasks = [Task(**task_payload) for task_payload in tasks_seed]
        db.session.add_all(seed_tasks)
        db.session.commit()

        user_count = User.count_all()
        category_count = Category.count_all()
        task_count = db.session.scalar(db.select(func.count(Task.id))) or 0

        print('Seed concluído com sucesso!')
        print(f'  {user_count} usuários')
        print(f'  {category_count} categorias')
        print(f'  {task_count} tasks')


if __name__ == '__main__':
    seed_data()
