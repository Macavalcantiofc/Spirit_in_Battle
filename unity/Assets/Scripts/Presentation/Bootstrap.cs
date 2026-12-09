using UnityEngine;

/// <summary>
/// Bootstrap da cena inicial (Fase 0).
/// Só prova que o build abre e renderiza: registra no log e mantém a
/// cena viva a 60 fps. A lógica do jogo entra nas próximas fases.
/// </summary>
public class Bootstrap : MonoBehaviour
{
    private void Start()
    {
        Debug.Log("[Spirit in Battle] Bootstrap OK - build vazio rodando.");
        Application.targetFrameRate = 60;
    }
}
