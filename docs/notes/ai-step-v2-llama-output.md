# AI step – v2 prompt, llama3.2 (3B), issue #1

## What to build
Represent the chess board as a 8x8 grid of squares, with each square having a color (light or dark) and a piece (if present). Also, represent all 16 pieces (rook, knight, bishop, queen, king, bishop, rook, and pawn for both white and black) in their starting position on the board.

## Why
The board and pieces are essential components of a chess game, and implementing them correctly is necessary for the rest of the game logic.

## Dependencies None

## Acceptance criteria
- [ ] Given the chess board, when a piece is at its starting position, its position is valid.
- [ ] Given the chess board, when a piece is at its starting position, its type (e.g., rook, knight, etc.) is correctly identified.
- [ ] Given the chess board, when a piece is captured, its position is updated to off the board.

## Out of scope
Implementing piece movement, capture rules, or any game logic until the board and pieces are correctly represented.

## Open questions
- Should the board and pieces be objects or arrays/dictionaries for easy access?
