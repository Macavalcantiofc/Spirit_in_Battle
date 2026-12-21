using UnityEngine;

/// <summary>
/// Dados de uma criatura do Spirit in Battle (modelo de GAME_DESIGN.md).
/// Criado como ScriptableObject para o conteúdo ser configurável sem
/// tocar em código. Fase 0: só dados, sem lógica de batalha.
/// </summary>
[CreateAssetMenu(fileName = "NewCreature", menuName = "Spirit in Battle/Creature")]
public class CreatureData : ScriptableObject
{
    public string creatureId;
    public string creatureName;
    public string description;
    public string affinity;
    public int health;
    public int power;
    public int defense;
    public int mobility;
    public string basicAttack;
    public string specialAbility;
    public string visualAsset;
    public string notes;
}
