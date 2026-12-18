from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import TodoForm
from .models import Todo


def task_list(request):
    tasks = Todo.objects.all()  # uses Meta.ordering
    return render(request, "tasks/task_list.html", {"tasks": tasks})


def task_detail(request, pk):
    task = get_object_or_404(Todo, pk=pk)
    return render(request, "tasks/task_detail.html", {"task": task})


def task_create(request):
    if request.method == "POST":
        form = TodoForm(request.POST)
        if form.is_valid():
            task = form.save()
            messages.success(request, "Task created.")
            return redirect("tasks:detail", pk=task.pk)
    else:
        form = TodoForm()
    return render(request, "tasks/task_form.html", {"form": form, "heading": "New task"})


def task_update(request, pk):
    task = get_object_or_404(Todo, pk=pk)
    if request.method == "POST":
        form = TodoForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, "Task updated.")
            return redirect("tasks:detail", pk=task.pk)
    else:
        form = TodoForm(instance=task)
    return render(
        request,
        "tasks/task_form.html",
        {"form": form, "task": task, "heading": "Edit task"},
    )


@require_POST
def task_toggle(request, pk):
    task = get_object_or_404(Todo, pk=pk)
    task.completed = not task.completed
    task.save(update_fields=["completed"])
    messages.success(
        request,
        f"Marked “{task.title}” as {'complete' if task.completed else 'incomplete'}.",
    )
    return redirect("tasks:list")


def task_delete(request, pk):
    task = get_object_or_404(Todo, pk=pk)
    if request.method == "POST":
        task.delete()
        messages.success(request, "Task deleted.")
        return redirect("tasks:list")
    # GET only shows the confirmation page.
    return render(request, "tasks/task_confirm_delete.html", {"task": task})
