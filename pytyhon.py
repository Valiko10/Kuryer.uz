from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from apps.couriers.models import Couriers
from .models import Order
from .forms import OrderForm


@login_required
def order_list(request):
    orders = Order.objects.filter(shop=request.user)
    holat = request.GET.get('holat')
    if holat:
        orders = orders.filter(holat=holat)
    return render(request, 'orders/list.html', {
        'orders': orders,
        'holatlar': Order.HOLATLAR,
        'joriy': holat,
    })


@login_required
def order_create(request):
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.shop = request.user
            order.save()
            return redirect('order_list')
    else:
        form = OrderForm()
    return render(request, 'orders/form.html', {'form': form})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, shop=request.user)
    couriers = Couriers.objects.filter(faol_nofaol=True)
    return render(request, 'orders/detail.html', {'order': order, 'couriers': couriers})


@login_required
def order_assign(request, pk):
    order = get_object_or_404(Order, pk=pk, shop=request.user)
    if request.method == 'POST':
        courier = get_object_or_404(Couriers, pk=request.POST['courier'], faol_nofaol=True)
        order.sotuvchi = courier
        order.holat = "Yo'lda"
        order.save()
    return redirect('order_detail', pk=order.pk)


@login_required
def order_deliver(request, pk):
    order = get_object_or_404(Order, pk=pk, shop=request.user)
    if request.method == 'POST' and order.holat == "Yo'lda":
        order.holat = 'Yetkazildi'
        order.save()
    return redirect('order_detail', pk=order.pk)


@login_required
def order_cancel(request, pk):
    order = get_object_or_404(Order, pk=pk, shop=request.user)
    if request.method == 'POST' and order.holat in ('Yangi', "Yo'lda"):
        order.holat = 'Bekor qilindi'
        order.save()
    return redirect('order_detail', pk=order.pk)

def order_track(request, token):
    order = get_object_or_404(Order, token=token)
    return render(request, 'orders/track.html', {'order': order})