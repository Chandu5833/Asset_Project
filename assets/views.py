from django.views.generic import ListView, CreateView, UpdateView
from django.shortcuts import redirect, get_object_or_404, render
from django.utils.timezone import now
from django.http import HttpResponse
from django.contrib.auth.mixins import LoginRequiredMixin
import openpyxl
from datetime import datetime

from .models import Asset, AssetHistory
from .forms import AssetForm


# ================= LIST VIEW =================
class AssetListView(LoginRequiredMixin, ListView):
    model = Asset
    template_name = 'assets/asset_list.html'
    context_object_name = 'assets'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['available_assets'] = Asset.objects.filter(category='available')
        context['damaged_assets'] = Asset.objects.filter(category='damaged')
        context['assigned_assets'] = Asset.objects.filter(category='assigned')
        return context


# ================= CREATE =================
class AssetCreateView(LoginRequiredMixin, CreateView):
    model = Asset
    form_class = AssetForm
    template_name = 'assets/asset_form.html'
    success_url = '/'


# ================= UPDATE =================
class AssetUpdateView(LoginRequiredMixin, UpdateView):
    model = Asset
    form_class = AssetForm
    template_name = 'assets/asset_form.html'
    success_url = '/'


# ================= ASSIGN =================
def assign_asset(request, pk):
    asset = get_object_or_404(Asset, pk=pk)

    if request.method == 'POST':
        employee_name = request.POST.get('employee_name')

        if employee_name:
            asset.assigned_to = employee_name
            asset.category = 'assigned'
            asset.assigned_at = now()
            asset.save()

            # SAVE HISTORY
            AssetHistory.objects.create(
                asset=asset,
                employee_name=employee_name,
                action='Assigned'
            )

    return redirect('/?tab=assigned')


# ================= RETURN =================
def return_asset(request, pk):
    asset = get_object_or_404(Asset, pk=pk)

    employee = asset.assigned_to

    asset.assigned_to = None
    asset.assigned_at = None
    asset.category = 'available'
    asset.save()

    # SAVE HISTORY
    AssetHistory.objects.create(
        asset=asset,
        employee_name=employee,
        action='Returned'
    )

    return redirect('/?tab=assigned')


# ================= DELETE =================
def delete_asset(request, pk):
    asset = get_object_or_404(Asset, pk=pk)
    tab = request.GET.get('tab', '')

    asset.delete()

    if tab:
        return redirect(f'/?tab={tab}')
    return redirect('/')


# ================= DASHBOARD =================
def dashboard(request):
    total = Asset.objects.count()
    available = Asset.objects.filter(category='available').count()
    assigned = Asset.objects.filter(category='assigned').count()
    damaged = Asset.objects.filter(category='damaged').count()

    return render(request, 'assets/dashboard.html', {
        'total': total,
        'available': available,
        'assigned': assigned,
        'damaged': damaged,
    })


# ================= HISTORY (FINAL FIXED) =================
def history_view(request):
    history = AssetHistory.objects.all().order_by('-action_time')

    employee = request.GET.get('employee')
    date = request.GET.get('date')
    action = request.GET.get('action')

    # 🔍 Employee filter
    if employee:
        history = history.filter(employee_name__icontains=employee.strip())

    # 📅 Date filter
    if date:
        try:
            date_obj = datetime.strptime(date, "%Y-%m-%d").date()
            history = history.filter(action_time__date=date_obj)
        except:
            pass

    # 🔥 ACTION FILTER (FIXED)
    if action and action != "":
        history = history.filter(action__iexact=action.strip())

    return render(request, 'assets/history.html', {'history': history})


# ================= EXPORT ASSETS =================
def export_excel(request):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Assets"

    ws.append(['Name', 'Serial', 'Status', 'Assigned To'])

    for asset in Asset.objects.all():
        ws.append([
            asset.name,
            asset.serial_number,
            asset.status,
            asset.assigned_to
        ])

    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename=assets.xlsx'

    wb.save(response)
    return response


# ================= EXPORT HISTORY =================
def export_history(request):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "History"

    ws.append(['Asset', 'Employee', 'Action', 'Date'])

    for h in AssetHistory.objects.all():
        ws.append([
            str(h.asset),
            h.employee_name,
            h.action,
            h.action_time.strftime('%d-%m-%Y %H:%M')
        ])

    response = HttpResponse(content_type='application/ms-excel')
    response['Content-Disposition'] = 'attachment; filename=history.xlsx'

    wb.save(response)
    return response