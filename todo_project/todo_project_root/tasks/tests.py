from django.test import TestCase
from django.urls import reverse

from .forms import TodoForm
from .models import Todo


class TodoFormTests(TestCase):
    def test_blank_title_rejected(self):
        self.assertFalse(TodoForm({"title": "", "description": ""}).is_valid())

    def test_whitespace_title_rejected(self):
        self.assertFalse(TodoForm({"title": "   ", "description": ""}).is_valid())

    def test_title_over_150_rejected(self):
        self.assertFalse(TodoForm({"title": "x" * 151}).is_valid())

    def test_title_150_ok(self):
        self.assertTrue(TodoForm({"title": "x" * 150}).is_valid())

    def test_created_at_not_in_form(self):
        self.assertNotIn("created_at", TodoForm().fields)


class TodoCrudTests(TestCase):
    def test_empty_list_message(self):
        r = self.client.get(reverse("tasks:list"))
        self.assertContains(r, "No tasks yet")

    def test_create_with_and_without_description(self):
        r = self.client.post(reverse("tasks:create"), {"title": "A", "description": "d"})
        self.assertEqual(r.status_code, 302)
        self.client.post(reverse("tasks:create"), {"title": "B"})
        self.assertEqual(Todo.objects.count(), 2)
        self.assertEqual(Todo.objects.get(title="B").description, "")

    def test_invalid_create_redisplays_with_values(self):
        r = self.client.post(reverse("tasks:create"), {"title": "  ", "description": "keep me"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "keep me")
        self.assertEqual(Todo.objects.count(), 0)

    def test_update_keeps_pk(self):
        t = Todo.objects.create(title="Old")
        self.client.post(reverse("tasks:update", args=[t.pk]), {"title": "New", "description": "x"})
        t.refresh_from_db()
        self.assertEqual((t.title, t.description), ("New", "x"))
        self.assertEqual(Todo.objects.count(), 1)

    def test_toggle_both_ways(self):
        t = Todo.objects.create(title="T")
        self.client.post(reverse("tasks:toggle", args=[t.pk]))
        t.refresh_from_db()
        self.assertTrue(t.completed)
        self.client.post(reverse("tasks:toggle", args=[t.pk]))
        t.refresh_from_db()
        self.assertFalse(t.completed)

    def test_toggle_get_not_allowed(self):
        t = Todo.objects.create(title="T")
        self.assertEqual(self.client.get(reverse("tasks:toggle", args=[t.pk])).status_code, 405)

    def test_delete_get_does_not_delete(self):
        t = Todo.objects.create(title="T")
        r = self.client.get(reverse("tasks:delete", args=[t.pk]))
        self.assertEqual(r.status_code, 200)
        self.assertTrue(Todo.objects.filter(pk=t.pk).exists())

    def test_delete_post_removes_only_selected_then_404(self):
        a = Todo.objects.create(title="A")
        b = Todo.objects.create(title="B")
        self.client.post(reverse("tasks:delete", args=[a.pk]))
        self.assertFalse(Todo.objects.filter(pk=a.pk).exists())
        self.assertTrue(Todo.objects.filter(pk=b.pk).exists())
        self.assertEqual(self.client.get(reverse("tasks:detail", args=[a.pk])).status_code, 404)

    def test_missing_task_404s(self):
        for name in ("detail", "update", "delete"):
            self.assertEqual(self.client.get(reverse(f"tasks:{name}", args=[9999])).status_code, 404)
