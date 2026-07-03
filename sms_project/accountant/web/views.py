from django.shortcuts import render,redirect,get_object_or_404
from .models import Accountant
from .forms import AddAccountantForm,EditAccountantForm
from django.db.models import Q


def accountants_list(request):
    accountants = Accountant.objects.all()

    return render(request, 'accountant/accountants_list.html',{'accountants':accountants})

def add_accountant(request):
    if request.method == 'POST':
        form = AddAccountantForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('accountants_list')
    else:
        form = AddAccountantForm()
    return render(request, 'add_accountant.html',{'form':form})

def edit_accountant(request,accountant_id):
    accountant = get_object_or_404(Accountant,id=accountant_id)
    if request.method == 'POST':
        form = EditAccountantForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('accountants_list')
    else:
        form = EditAccountantForm()
    return render(request, 'add_accountant.html',{'form':form})

def delete_accountant(request,accountant_id):
    accountant = get_object_or_404(Accountant,id=accountant_id)
    if request.method == 'POST':
        accountant.delete()
        return redirect('accountants_list')
    return render(request, 'accountant/delete_accountant.html',{'accountant':accountant})


# Create your views here.
