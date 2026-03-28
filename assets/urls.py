from django.urls import path
from .views import (
    AssetListView,
    AssetCreateView,
    AssetUpdateView,
    assign_asset,
    return_asset,
    delete_asset,
    dashboard,
    history_view,
    export_excel,
    export_history,
)

urlpatterns = [
    # Home
    path('', AssetListView.as_view(), name='asset_list'),

    # Add Asset
    path('add/', AssetCreateView.as_view(), name='add_asset'),

    # Edit Asset
    path('edit/<int:pk>/', AssetUpdateView.as_view(), name='edit_asset'),

    # Assign Asset
    path('assign/<int:pk>/', assign_asset, name='assign_asset'),

    # 🔄 Return Asset
    path('return/<int:pk>/', return_asset, name='return_asset'),

    # Delete Asset
    path('delete/<int:pk>/', delete_asset, name='delete_asset'),

    # Dashboard
    path('dashboard/', dashboard, name='dashboard'),

    # 🧾 History
    path('history/', history_view, name='history'),

    # Export
    path('export/', export_excel, name='export_excel'),
    path('history/export/', export_history, name='export_history'),
]