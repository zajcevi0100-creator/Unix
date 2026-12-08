from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


@dataclass
class DFA:
    pattern: str
    alphabet: Tuple[str, ...]
    transitions: Dict[int, Dict[str, int]]

    @property
    def states(self) -> Tuple[int, ...]:
        return tuple(range(len(self.pattern) + 1))

    @property
    def start_state(self) -> int:
        return 0

    @property
    def final_states(self) -> frozenset:
        return frozenset({len(self.pattern)})

    def next_state(self, state: int, symbol: str) -> int:
        return self.transitions[state][symbol]


def normalize(text: str) -> str:
    return text.casefold()


def build_alphabet(text: str, pattern: str) -> Tuple[str, ...]:
    return tuple(sorted(set(text) | set(pattern)))


def longest_prefix_suffix(pattern: str, value: str) -> int:
    limit = min(len(pattern), len(value))
    for length in range(limit, -1, -1):
        if value.endswith(pattern[:length]):
            return length
    return 0


def build_dfa(pattern: str, alphabet: Iterable[str]) -> DFA:
    if not pattern:
        raise ValueError("Образец не должен быть пустым.")

    alphabet = tuple(sorted(set(alphabet)))
    if not alphabet:
        raise ValueError("Алфавит не должен быть пустым.")

    transitions: Dict[int, Dict[str, int]] = {}
    for state in range(len(pattern) + 1):
        transitions[state] = {}
        prefix_already_matched = pattern[:state]

        for symbol in alphabet:
            candidate = prefix_already_matched + symbol
            transitions[state][symbol] = longest_prefix_suffix(pattern, candidate)

    return DFA(pattern, alphabet, transitions)


def search_text(text: str, pattern: str) -> Tuple[DFA, List[int]]:
    text = normalize(text)
    pattern = normalize(pattern)

    if not pattern:
        raise ValueError("Образец не должен быть пустым.")

    alphabet = build_alphabet(text, pattern)
    dfa = build_dfa(pattern, alphabet)

    state = dfa.start_state
    matches: List[int] = []

    for index, symbol in enumerate(text):
        state = dfa.next_state(state, symbol)

        if state in dfa.final_states:
            matches.append(index - len(pattern) + 1)

    return dfa, matches
def print_transition_table(dfa: DFA) -> None:
    print("Состояние | " + " | ".join(repr(ch) for ch in dfa.alphabet))
    for state in dfa.states:
        values = [str(dfa.transitions[state][ch]) for ch in dfa.alphabet]
        print(f"{state:^9} | " + " | ".join(values))
def main() -> None:
    file_path = input("Путь к текстовому файлу: ").strip()
    pattern = input("Искомая подстрока: ")

    try:
        text = Path(file_path).read_text(encoding="utf-8")
        dfa, matches = search_text(text, pattern)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Ошибка: {error}")
        return

    print(f"\nНайдено вхождений: {len(matches)}")
    for number, position in enumerate(matches, start=1):
        print(f"{number}. позиция {position + 1}")
    print("\n=== ТРАССИРОВКА РАБОТЫ АВТОМАТА ===")
    text_norm = normalize(text)
    pattern_norm = normalize(pattern)
    
    state = dfa.start_state
    for index, symbol in enumerate(text_norm):
        old_state = state
        state = dfa.next_state(state, symbol)
        
        disp_sym = symbol
        if symbol == " ": disp_sym = "SPACE"
        elif symbol == "\n": disp_sym = "\\n"
        elif symbol == "\t": disp_sym = "\\t"
        
        print(f"  [{index:>3}] q{old_state} --'{disp_sym}'--> q{state}", end="")
        
        if state in dfa.final_states:
            print("  <--- СОВПАДЕНИЕ!")
        else:
            print()
    print("\nТаблица переходов:")
    print_transition_table(dfa)

if __name__ == "__main__":
    main()
