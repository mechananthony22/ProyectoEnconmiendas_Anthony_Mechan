import asyncio
import json
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views import View
from .models import Encomienda


async def dashboard_stats_async(request):
    """
    Endpoint async que calcula las estadisticas del dashboard.
    ANTES (sincrono): 4 queries secuenciales = 4 * 10ms = 40ms
    AHORA (async): 4 queries en paralelo = max(10ms) = 10ms
    """
    if not request.user.is_authenticated:
        from django.http import HttpResponse
        return HttpResponse(status=401)

    hoy = timezone.now().date()

    activas, en_transito, con_retraso, entregadas_hoy = await asyncio.gather(
        Encomienda.objects.activas().acount(),
        Encomienda.objects.en_transito().acount(),
        Encomienda.objects.con_retraso().acount(),
        Encomienda.objects.filter(
            estado='EN', fecha_entrega_real=hoy
        ).acount(),
    )

    return JsonResponse({
        'activas': activas,
        'en_transito': en_transito,
        'con_retraso': con_retraso,
        'entregadas_hoy': entregadas_hoy,
    })


async def enviar_notificacion_email(enc, nuevo_estado: str):
    """Envia un email de notificacion. Puede tardar 500ms."""
    await asyncio.sleep(0.5)
    print(f'Email enviado: {enc.codigo} -> {nuevo_estado}')


async def registrar_en_log_externo(enc, estado: str):
    """Registra el cambio en un sistema de logs externo."""
    import httpx
    async with httpx.AsyncClient() as client:
        await client.post(
            'https://logs.empresa.pe/api/encomiendas',
            json={'codigo': enc.codigo, 'estado': estado},
            timeout=3.0
        )


@method_decorator(login_required, name='dispatch')
class CambiarEstadoAsyncView(View):
    """
    Vista async que cambia el estado y lanza las notificaciones
    en background sin hacer esperar al cliente.
    """

    async def post(self, request, pk):
        enc = await Encomienda.objects.aget(pk=pk)
        nuevo_estado = request.POST.get('estado')
        observacion = request.POST.get('observacion', '')

        if nuevo_estado == enc.estado:
            return JsonResponse({
                'error': f'La encomienda ya está en estado {enc.get_estado_display()}'
            }, status=400)

        enc.estado = nuevo_estado
        if nuevo_estado == 'EN':
            enc.fecha_entrega_real = timezone.now().date()
        await enc.asave()

        asyncio.create_task(
            enviar_notificacion_email(enc, nuevo_estado)
        )
        asyncio.create_task(
            registrar_en_log_externo(enc, nuevo_estado)
        )

        return JsonResponse({'ok': True, 'estado': nuevo_estado})