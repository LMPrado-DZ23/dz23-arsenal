# language: pt
Feature: login
  Scenario: sucesso
    Given que existe conta ativa
    When informo a senha correta
    Then recebo acesso ao painel
