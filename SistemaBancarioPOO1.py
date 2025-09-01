from abc import ABC, abstractmethod
from datetime import datetime


class Cliente:
    @abstractmethod
    def __init__(cls, endereco):
        cls.endereco = endereco
        cls.contas = []

    def realizar_transacao(cls, conta, transacao):
        transacao.registrar(conta)

    def adicionar_conta(cls, conta):
        cls.contas.append(conta)


class PessoaFisica(Cliente):
    def __init__(cls, nome, data_nascimento, cpf, endereco):
        super().__init__(endereco)
        cls.nome = nome
        cls.data_nascimento = data_nascimento
        cls.cpf = cpf


class Conta:
    def __init__(cls, numero, cliente):
        cls._saldo = 0
        cls._numero = numero
        cls._agencia = "0001"
        cls._cliente = cliente
        cls._historico = Historico()

    @classmethod
    def nova_conta(cls, cliente, numero):
        return cls(numero, cliente)

    @property
    def saldo(cls):
        return cls._saldo

    @property
    def numero(cls):
        return cls._numero

    @property
    def agencia(cls):
        return cls._agencia

    @property
    def cliente(cls):
        return cls._cliente

    @property
    def historico(cls):
        return cls._historico

    def sacar(cls, valor):
        saldo = cls.saldo
        excedeu_saldo = valor > saldo

        if excedeu_saldo:
            print("\n@@@ Operação falhou! Você não tem saldo suficiente. @@@")

        elif valor > 0:
            cls._saldo -= valor
            print("\n=== Saque realizado com sucesso! ===")
            return True

        else:
            print("\n@@@ Operação falhou! O valor informado é inválido. @@@")

        return False

    def depositar(cls, valor):
        if valor > 0:
            cls._saldo += valor
            print("\n=== Depósito realizado com sucesso! ===")
        else:
            print("\n@@@ Operação falhou! O valor informado é inválido. @@@")
            return False

        return True


class ContaCorrente(Conta):
    def __init__(cls, numero, cliente, limite=500, limite_saques=3):
        super().__init__(numero, cliente)
        cls.limite = limite
        cls.limite_saques = limite_saques

    def sacar(cls, valor):
        numero_saques = len(
            [transacao for transacao in cls.historico.transacoes if transacao["tipo"] == Saque.__name__]
        )

        excedeu_limite = valor > cls.limite
        excedeu_saques = numero_saques >= cls.limite_saques

        if excedeu_limite:
            print("\n@@@ Operação falhou! O valor do saque excede o limite. @@@")

        elif excedeu_saques:
            print("\n@@@ Operação falhou! Número máximo de saques excedido. @@@")

        else:
            return super().sacar(valor)

        return False

    def __str__(cls):
        return f"""\
            Agência:\t{cls.agencia}
            C/C:\t\t{cls.numero}
            Titular:\t{cls.cliente.nome}
        """


class Historico:
    def __init__(cls):
        cls._transacoes = []

    @property
    def transacoes(cls):
        return cls._transacoes

    def adicionar_transacao(cls, transacao):
        cls._transacoes.append(
            {
                "tipo": transacao.__class__.__name__,
                "valor": transacao.valor,
                "data": datetime.now().strftime("%d-%m-%Y %H:%M:%s"),
            }
        )


class Transacao(ABC):
    @abstractmethod
    def valor(self):
        pass
    def registrar(self, conta):
        pass


class Saque(Transacao):
    def __init__(cls, valor):
        cls._valor = valor

    @property
    def valor(cls):
        return cls._valor

    def registrar(cls, conta):
        sucesso_transacao = conta.sacar(cls.valor)

        if sucesso_transacao:
            conta.historico.adicionar_transacao(cls)


class Deposito(Transacao):
    def __init__(cls, valor):
        cls._valor = valor

    @property
    def valor(cls):
        return cls._valor

    def registrar(cls, conta):
        sucesso_transacao = conta.depositar(cls.valor)

        if sucesso_transacao:
            conta.historico.adicionar_transacao(cls)