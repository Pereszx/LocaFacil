# utils/populate_data.py
"""
Utilitário para popular dados iniciais no banco de dados
Cria usuários, veículos e adaptações de exemplo
"""
from models import db
from models.user_model import Usuario, Cliente, Funcionario
from models.veiculo_model import Veiculo, Adaptacao
from datetime import date


def populate_initial_data():
    """
    Popula o banco de dados com dados iniciais se estiver vazio
    """
    # Verifica se já existem dados
    # Verifica se já existem dados
    if Usuario.query.first() is not None:
        return
    
    print("Populando banco de dados com dados iniciais...")
    
    try:
        # ========== ADAPTAÇÕES ==========
        adaptacoes_data = [
            {'tipo': 'Rampa de Acesso', 'desc': 'Rampa para cadeira de rodas'},
            {'tipo': 'Direção Hidráulica Adaptada', 'desc': 'Direção adaptada para pessoas com mobilidade reduzida'},
            {'tipo': 'Câmbio Automático', 'desc': 'Câmbio automático para facilitar condução'},
            {'tipo': 'Controles Manuais', 'desc': 'Acelerador e freio adaptados para controle manual'},
            {'tipo': 'Elevador de Cadeira', 'desc': 'Elevador automático para cadeira de rodas'},
            {'tipo': 'Espaço Ampliado', 'desc': 'Espaço interno ampliado para acomodação'},
        ]
        
        adaptacoes = []
        for adapt_data in adaptacoes_data:
            adaptacao = Adaptacao(
                tipo_adaptacao=adapt_data['tipo'],
                descricao=adapt_data['desc']
            )
            db.session.add(adaptacao)
            adaptacoes.append(adaptacao)
        
        db.session.flush()
        
        # ========== USUÁRIOS ==========
        # Administrador
        admin = Usuario(
            nome='Administrador',
            email='admin@locafacil.com',
            tipo_usuario='Administrador',
            ativo=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.flush()
        
        func_admin = Funcionario(
            usuario_id=admin.id,
            matricula='ADM001',
            departamento='Administração',
            data_admissao=date(2020, 1, 1),
            salario=5000.00
        )
        db.session.add(func_admin)
        
        # Funcionário
        funcionario = Usuario(
            nome='João Silva',
            email='joao@locafacil.com',
            tipo_usuario='Funcionario',
            ativo=True
        )
        funcionario.set_password('func123')
        db.session.add(funcionario)
        db.session.flush()
        
        func_joao = Funcionario(
            usuario_id=funcionario.id,
            matricula='FUNC001',
            departamento='Atendimento',
            data_admissao=date(2021, 6, 15),
            salario=3000.00
        )
        db.session.add(func_joao)
        
        # Cliente 1
        cliente1 = Usuario(
            nome='Maria Santos',
            email='maria@email.com',
            tipo_usuario='Cliente',
            ativo=True
        )
        cliente1.set_password('cliente123')
        db.session.add(cliente1)
        db.session.flush()
        
        cliente1_data = Cliente(
            usuario_id=cliente1.id,
            cpf='123.456.789-00',
            telefone='(11) 98765-4321',
            endereco='Rua das Flores, 123 - São Paulo/SP',
            is_pcd=False,
            cnh='12345678900',
            data_nascimento=date(1990, 5, 20)
        )
        db.session.add(cliente1_data)
        
        # Cliente 2 (PCD)
        cliente2 = Usuario(
            nome='Carlos Oliveira',
            email='carlos@email.com',
            tipo_usuario='Cliente',
            ativo=True
        )
        cliente2.set_password('cliente123')
        db.session.add(cliente2)
        db.session.flush()
        
        cliente2_data = Cliente(
            usuario_id=cliente2.id,
            cpf='987.654.321-00',
            telefone='(11) 91234-5678',
            endereco='Av. Paulista, 1000 - São Paulo/SP',
            is_pcd=True,
            cnh='98765432100',
            data_nascimento=date(1985, 8, 10)
        )
        db.session.add(cliente2_data)
        
        # ========== VEÍCULOS ==========
        # Veículo 1 - Normal
        veiculo1 = Veiculo(
            placa='ABC1234',
            marca='Volkswagen',
            modelo='Gol',
            ano=2022,
            cor='Branco',
            valor_diaria=120.00,
            status='Disponível',
            quilometragem=15000,
            combustivel='Flex',
            numero_portas=4,
            capacidade_passageiros=5,
            descricao='Carro econômico e confortável',
            is_adaptado=False
        )
        db.session.add(veiculo1)
        
        # Veículo 2 - Normal
        veiculo2 = Veiculo(
            placa='DEF5678',
            marca='Chevrolet',
            modelo='Onix',
            ano=2023,
            cor='Prata',
            valor_diaria=130.00,
            status='Disponível',
            quilometragem=8000,
            combustivel='Flex',
            numero_portas=4,
            capacidade_passageiros=5,
            descricao='Modelo novo com ar condicionado',
            is_adaptado=False
        )
        db.session.add(veiculo2)
        
        # Veículo 3 - Adaptado
        veiculo3 = Veiculo(
            placa='GHI9012',
            marca='Fiat',
            modelo='Doblo',
            ano=2021,
            cor='Azul',
            valor_diaria=180.00,
            status='Disponível',
            quilometragem=25000,
            combustivel='Flex',
            numero_portas=5,
            capacidade_passageiros=7,
            descricao='Van adaptada para PCD com rampa de acesso',
            is_adaptado=True
        )
        db.session.add(veiculo3)
        db.session.flush()
        
        # Adiciona adaptações ao veículo 3
        veiculo3.adaptacoes.append(adaptacoes[0])  # Rampa de Acesso
        veiculo3.adaptacoes.append(adaptacoes[4])  # Elevador de Cadeira
        veiculo3.adaptacoes.append(adaptacoes[5])  # Espaço Ampliado
        
        # Veículo 4 - Adaptado
        veiculo4 = Veiculo(
            placa='JKL3456',
            marca='Honda',
            modelo='Civic',
            ano=2022,
            cor='Preto',
            valor_diaria=200.00,
            status='Disponível',
            quilometragem=12000,
            combustivel='Flex',
            numero_portas=4,
            capacidade_passageiros=5,
            descricao='Sedan com controles manuais adaptados',
            is_adaptado=True
        )
        db.session.add(veiculo4)
        db.session.flush()
        
        # Adiciona adaptações ao veículo 4
        veiculo4.adaptacoes.append(adaptacoes[1])  # Direção Hidráulica Adaptada
        veiculo4.adaptacoes.append(adaptacoes[2])  # Câmbio Automático
        veiculo4.adaptacoes.append(adaptacoes[3])  # Controles Manuais
        
        # Veículo 5 - Normal
        veiculo5 = Veiculo(
            placa='MNO7890',
            marca='Toyota',
            modelo='Corolla',
            ano=2023,
            cor='Prata',
            valor_diaria=220.00,
            status='Disponível',
            quilometragem=5000,
            combustivel='Flex',
            numero_portas=4,
            capacidade_passageiros=5,
            descricao='Sedan executivo com todos os opcionais',
            is_adaptado=False
        )
        db.session.add(veiculo5)
        
        # Veículo 6 - Normal
        veiculo6 = Veiculo(
            placa='PQR2345',
            marca='Hyundai',
            modelo='HB20',
            ano=2022,
            cor='Vermelho',
            valor_diaria=110.00,
            status='Disponível',
            quilometragem=18000,
            combustivel='Flex',
            numero_portas=4,
            capacidade_passageiros=5,
            descricao='Compacto ideal para cidade',
            is_adaptado=False
        )
        db.session.add(veiculo6)
        
        # Veículo 7 - SUV
        veiculo7 = Veiculo(
            placa='STU6789',
            marca='Jeep',
            modelo='Renegade',
            ano=2023,
            cor='Verde',
            valor_diaria=190.00,
            status='Disponível',
            quilometragem=10000,
            combustivel='Diesel',
            numero_portas=4,
            capacidade_passageiros=5,
            descricao='SUV robusto para todos os terrenos',
            is_adaptado=False
        )
        db.session.add(veiculo7)
        
        # Veículo 8 - Elétrico
        veiculo8 = Veiculo(
            placa='VWX0123',
            marca='Nissan',
            modelo='Leaf',
            ano=2024,
            cor='Branco',
            valor_diaria=250.00,
            status='Disponível',
            quilometragem=2000,
            combustivel='Elétrico',
            numero_portas=4,
            capacidade_passageiros=5,
            descricao='Carro 100% elétrico, sustentável e moderno',
            is_adaptado=False
        )
        db.session.add(veiculo8)
        
        # Veículo 9 - Adaptado (Câmbio Automático)
        veiculo9 = Veiculo(
            placa='YZA4567',
            marca='Ford',
            modelo='Focus',
            ano=2020,
            cor='Cinza',
            valor_diaria=140.00,
            status='Disponível',
            quilometragem=35000,
            combustivel='Flex',
            numero_portas=4,
            capacidade_passageiros=5,
            descricao='Hatch com câmbio automático para maior conforto',
            is_adaptado=True
        )
        db.session.add(veiculo9)
        db.session.flush()
        veiculo9.adaptacoes.append(adaptacoes[2]) # Câmbio Automático
        
        # Veículo 10 - Luxo
        veiculo10 = Veiculo(
            placa='BCD8901',
            marca='BMW',
            modelo='Série 3',
            ano=2023,
            cor='Preto',
            valor_diaria=400.00,
            status='Disponível',
            quilometragem=5000,
            combustivel='Gasolina',
            numero_portas=4,
            capacidade_passageiros=5,
            descricao='Sedan de luxo, alta performance e conforto',
            is_adaptado=False
        )
        db.session.add(veiculo10)
        
        # Commit de todas as alterações
        db.session.commit()
        
        print("✓ Dados iniciais inseridos com sucesso!")
        print(f"  - {len(adaptacoes)} adaptações criadas")
        print("  - 4 usuários criados (1 admin, 1 funcionário, 2 clientes)")
        print("  - 10 veículos criados (3 adaptados, 7 normais)")
        
    except Exception as e:
        db.session.rollback()
        print(f"✗ Erro ao popular dados iniciais: {e}")
        raise

if __name__ == '__main__':
    # Este script deve ser executado a partir do diretório raiz do projeto
    # Ex: python3.11 utils/populate_data.py
    # O contexto da aplicação é criado no app.py, que chama esta função.
    # Se for executado separadamente, é necessário criar o contexto manualmente.
    # Por simplicidade, vamos assumir que ele será chamado pelo app.py ou que o contexto será criado.
    # Para execução manual, o código abaixo seria necessário, mas causa problemas de importação.
    # from app import create_app
    # app = create_app('development')
    # with app.app_context():
    #     populate_initial_data()
    pass
