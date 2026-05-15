from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Ruta

@login_required
def ruta_lista(request):
    rutas = Ruta.objects.filter(estado=1).order_by('destino')
    return render(request, 'rutas/lista.html', {'rutas': rutas})
