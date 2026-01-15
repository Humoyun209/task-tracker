from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from core.models import User, Project, Task
from rest_framework_simplejwt.tokens import RefreshToken
from datetime import date, timedelta


class BaseAPITestCase(APITestCase):
    def create_user_and_authenticate(self, email="user@test.com"):
        user = User.objects.create_user(
            email=email,
            name="Test User",
            password="strongpassword123",
        )
        refresh = RefreshToken.for_user(user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
        return user


class AuthTests(APITestCase):
    def test_user_registration(self):
        """POST /api/register/"""
        url = reverse("register")
        data = {
            "email": "newuser@test.com",
            "name": "New User",
            "password": "password123",
        }
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email="newuser@test.com").exists())


class ProjectTests(BaseAPITestCase):
    def test_create_project(self):
        user = self.create_user_and_authenticate()

        url = reverse("projects-list")
        data = {
            "name": "Test Project",
            "description": "Project description",
        }
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Project.objects.count(), 1)
        self.assertEqual(Project.objects.first().owner, user)

    def test_user_sees_only_own_projects(self):
        user1 = self.create_user_and_authenticate("user1@test.com")
        Project.objects.create(name="User1 Project", owner=user1)

        user2 = User.objects.create_user(
            email="user2@test.com",
            name="User2",
            password="password123",
        )
        Project.objects.create(name="User2 Project", owner=user2)

        response = self.client.get(reverse("projects-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["name"], "User1 Project")


class TaskTests(BaseAPITestCase):
    def setUp(self):
        self.user = self.create_user_and_authenticate()
        self.project = Project.objects.create(
            name="Project",
            owner=self.user,
        )

    def test_create_task(self):
        url = reverse("tasks-list")
        data = {
            "title": "Test Task",
            "description": "Task description",
            "project_id": self.project.id,
            "priority": "high",
            "due_date": date.today() + timedelta(days=1),
        }

        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 1)

    def test_filter_tasks_by_status(self):
        Task.objects.create(
            title="Done task",
            project=self.project,
            status="done",
        )
        Task.objects.create(
            title="Todo task",
            project=self.project,
            status="todo",
        )

        url = reverse("tasks-list") + "?status=done"
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["status"], "done")

    def test_update_task_status(self):
        task = Task.objects.create(
            title="Task",
            project=self.project,
        )

        url = reverse("tasks-status", args=[task.id])
        response = self.client.patch(url, {"status": "done"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        task.refresh_from_db()
        self.assertEqual(task.status, "done")

    def test_delete_task(self):
        task = Task.objects.create(
            title="Task to delete",
            project=self.project,
        )

        url = reverse("tasks-detail", args=[task.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Task.objects.filter(id=task.id).exists())


class PermissionTests(BaseAPITestCase):
    def test_cannot_access_other_users_task(self):
        user1 = self.create_user_and_authenticate("user1@test.com")
        project1 = Project.objects.create(name="P1", owner=user1)
        task = Task.objects.create(title="Task", project=project1)

        user2 = User.objects.create_user(
            email="user2@test.com",
            name="User2",
            password="password123",
        )
        refresh = RefreshToken.for_user(user2)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")

        url = reverse("tasks-detail", args=[task.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
