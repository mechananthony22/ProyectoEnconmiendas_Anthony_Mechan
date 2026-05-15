from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Cliente

@login_required
def cliente_lista(request):
    clientes = Cliente.objects.filter(estado=1).order_by('apellidos', 'nombres')
    return render(request, 'clientes/lista.html', {'clientes': clientes})
