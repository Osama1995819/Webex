import random
from typing import List, Tuple

# --- User's function under test ---
def bowling_score(frames):
    total_score = 0
    for i,frame in enumerate(frames):
        current_frame_score = sum(frame)
        if i < len(frames):
            if current_frame_score == 10 and len(frame) == 2:  # spare condition
                current_frame_score  += frames[i+1][0]
            elif current_frame_score == 10 and len(frame) == 1:  # strike condition
                if len(frames[i+1]) > 1:
                    current_frame_score += frames[i+1][0] + frames[i+1][1]
                else:  # a strike followed by another strike
                    current_frame_score +=  10 + frames[i+2][0]
        total_score += current_frame_score
    return total_score

# --- Reference implementation ---

def score_bowling_reference(frames: List[List[int]]) -> int:
    """
    Robust reference scorer that accepts exactly 10 frames where:
    - Frames 1..9 are either [10] (strike) or [a, b] with a+b <= 10
    - Frame 10 is one of:
        [a, b] with a+b < 10 (open)
        [a, b, c] where (a == 10) or (a + b == 10) (strike/spare bonus rolls included)
    The function computes the canonical bowling score.
    """
    if not isinstance(frames, list) or len(frames) != 10:
        raise ValueError("frames must be a list of exactly 10 frames")

    # Flatten rolls
    rolls: List[int] = []
    for idx, frame in enumerate(frames):
        if not isinstance(frame, list) or not frame:
            raise ValueError(f"frame {idx+1} must be a non-empty list")
        for pins in frame:
            if not isinstance(pins, int):
                raise ValueError("all rolls must be integers")
            if pins < 0 or pins > 10:
                raise ValueError("each roll must be between 0 and 10")
        # Basic sanity for frames 1..9
        if idx < 9:
            if len(frame) == 1:
                if frame[0] != 10:
                    raise ValueError(f"frame {idx+1}: single-roll must be a strike (10)")
            elif len(frame) == 2:
                if frame[0] + frame[1] > 10:
                    raise ValueError(f"frame {idx+1}: two-roll total cannot exceed 10")
            else:
                raise ValueError(f"frame {idx+1}: must have 1 or 2 rolls")
        else:
            # 10th frame validation
            if len(frame) == 2:
                if frame[0] + frame[1] >= 10:
                    raise ValueError("10th frame with 2 rolls must be open (<10)")
            elif len(frame) == 3:
                a, b, c = frame
                if not (a == 10 or a + b == 10):
                    raise ValueError("10th frame with 3 rolls requires strike or spare")
            else:
                raise ValueError("10th frame must have 2 or 3 rolls")
        rolls.extend(frame)

    # Score using rolls
    score = 0
    roll_index = 0
    for frame_idx in range(10):
        first = rolls[roll_index]
        if first == 10:  # strike
            score += 10 + rolls[roll_index + 1] + rolls[roll_index + 2]
            roll_index += 1
        else:
            second = rolls[roll_index + 1]
            frame_sum = first + second
            if frame_sum == 10:  # spare
                score += 10 + rolls[roll_index + 2]
            else:
                score += frame_sum
            roll_index += 2
    return score

# --- Random game generator ---

def generate_random_game(rng: random.Random) -> List[List[int]]:
    frames: List[List[int]] = []
    # Frames 1..9
    for _ in range(9):
        if rng.random() < 0.35:  # strike
            frames.append([10])
            continue
        first = rng.randint(0, 9)
        second = rng.randint(0, 10 - first)
        frames.append([first, second])

    # 10th frame
    # Decide scenario: strike, spare, or open
    tenth_type = rng.random()
    if tenth_type < 0.33:
        # Strike in 10th
        b1 = rng.randint(0, 10)
        if b1 == 10:
            b2 = rng.randint(0, 10)
        else:
            b2 = rng.randint(0, 10 - b1)
        frames.append([10, b1, b2])
    elif tenth_type < 0.66:
        # Spare in 10th
        first = rng.randint(0, 9)
        second = 10 - first
        b = rng.randint(0, 10)
        frames.append([first, second, b])
    else:
        # Open 10th
        # For an open 10th frame, ensure total < 10 unequivocally by limiting bounds
        first = rng.randint(0, 9)
        second = rng.randint(0, 9 - first)
        frames.append([first, second])

    return frames

# --- Fixed test cases ---

def fixed_tests() -> List[Tuple[List[List[int]], int]]:
    tests: List[Tuple[List[List[int]], int]] = []

    # Gutter game
    tests.append(([[0,0]] * 9 + [[0,0]], 0))

    # All ones
    tests.append(([[1,1]] * 9 + [[1,1]], 20))

    # All spares (5,5) with bonus 5 -> 150
    tests.append(([[5,5]] * 9 + [[5,5,5]], 150))

    # Perfect game -> 300
    tests.append(([[10]] * 9 + [[10,10,10]], 300))

    # Example from the user
    tests.append(([[8,1],[6,4],[8,2],[4,0],[10],[6,3],[8,2],[7,2],[2,0],[5,4]],
                  score_bowling_reference([[8,1],[6,4],[8,2],[4,0],[10],[6,3],[8,2],[7,2],[2,0],[5,4]])))

    # Strike then spare in 10th
    tests.append(([[10]] * 8 + [[10]] + [[5,5,7]],
                  score_bowling_reference([[10]] * 8 + [[10]] + [[5,5,7]])))

    # Complex mixed game
    frames = [[9,1],[10],[7,3],[6,1],[10],[10],[5,5],[0,10],[8,1],[9,1,10]]
    tests.append((frames, score_bowling_reference(frames)))

    return tests


def validate(num_random: int = 20000, seed: int = 1337) -> None:
    rng = random.Random(seed)

    failures = []  # (frames, expected, got, err)
    fixed = fixed_tests()

    # Run fixed tests
    for frames, expected in fixed:
        try:
            got = bowling_score(frames)
            if got != expected:
                failures.append((frames, expected, got, None))
        except Exception as e:
            failures.append((frames, expected, None, repr(e)))

    # Run randomized tests
    for _ in range(num_random):
        frames = generate_random_game(rng)
        expected = score_bowling_reference(frames)
        try:
            got = bowling_score(frames)
            if got != expected:
                failures.append((frames, expected, got, None))
        except Exception as e:
            failures.append((frames, expected, None, repr(e)))

    total = len(fixed) + num_random
    print(f"Total tests: {total}")
    print(f"Failures: {len(failures)}")
    if failures:
        print("\nSample failures (up to 20):")
        for frames, expected, got, err in failures[:20]:
            print("frames=", frames)
            if err is None:
                print(f"expected={expected}, got={got}")
            else:
                print(f"expected={expected}, error={err}")
            print("-")


if __name__ == "__main__":
    validate()
