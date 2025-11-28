// main.js - JavaScript principal do sistema LocaFácil

// Auto-fechar mensagens flash após 5 segundos
document.addEventListener('DOMContentLoaded', function() {
    const alerts = document.querySelectorAll('.alert');
    
    alerts.forEach(function(alert) {
        setTimeout(function() {
            alert.style.opacity = '0';
            setTimeout(function() {
                alert.remove();
            }, 300);
        }, 5000);
    });
});

// Confirmação antes de deletar
function confirmDelete(message) {
    return confirm(message || 'Tem certeza que deseja excluir este item?');
}

// Validação de formulários
function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return true;
    
    const requiredFields = form.querySelectorAll('[required]');
    let isValid = true;
    
    requiredFields.forEach(function(field) {
        if (!field.value.trim()) {
            field.style.borderColor = 'var(--danger-color)';
            isValid = false;
        } else {
            field.style.borderColor = 'var(--border-color)';
        }
    });
    
    if (!isValid) {
        alert('Por favor, preencha todos os campos obrigatórios.');
    }
    
    return isValid;
}

// Formatação de CPF
function formatCPF(input) {
    let value = input.value.replace(/\D/g, '');
    value = value.replace(/(\d{3})(\d)/, '$1.$2');
    value = value.replace(/(\d{3})(\d)/, '$1.$2');
    value = value.replace(/(\d{3})(\d{1,2})$/, '$1-$2');
    input.value = value;
}

// Formatação de telefone
function formatPhone(input) {
    let value = input.value.replace(/\D/g, '');
    value = value.replace(/^(\d{2})(\d)/g, '($1) $2');
    value = value.replace(/(\d)(\d{4})$/, '$1-$2');
    input.value = value;
}

// Formatação de placa de veículo
function formatPlaca(input) {
    input.value = input.value.toUpperCase();
}

// Calcular valor total da locação
function calcularValorLocacao() {
    const dataRetirada = document.getElementById('data_retirada');
    const dataDevolucao = document.getElementById('data_devolucao');
    const valorDiaria = document.getElementById('valor_diaria');
    const valorTotal = document.getElementById('valor_total');
    
    if (dataRetirada && dataDevolucao && valorDiaria && valorTotal) {
        const inicio = new Date(dataRetirada.value);
        const fim = new Date(dataDevolucao.value);
        
        if (inicio && fim && fim > inicio) {
            const dias = Math.ceil((fim - inicio) / (1000 * 60 * 60 * 24));
            const diaria = parseFloat(valorDiaria.value);
            const total = dias * diaria;
            
            valorTotal.textContent = 'R$ ' + total.toFixed(2).replace('.', ',');
        }
    }
}

// Preview de imagem
function previewImage(input) {
    if (input.files && input.files[0]) {
        const reader = new FileReader();
        
        reader.onload = function(e) {
            const preview = document.getElementById('image-preview');
            if (preview) {
                preview.src = e.target.result;
                preview.style.display = 'block';
            }
        };
        
        reader.readAsDataURL(input.files[0]);
    }
}

// Máscara de moeda
function formatCurrency(input) {
    let value = input.value.replace(/\D/g, '');
    value = (parseInt(value) / 100).toFixed(2);
    value = value.replace('.', ',');
    value = value.replace(/(\d)(?=(\d{3})+(?!\d))/g, '$1.');
    input.value = value;
}
