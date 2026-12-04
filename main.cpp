#include "raylib.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <vector>

// window and board size
const int WIDTH = 1160;
const int HEIGHT = 800;
const int CELL = 76;
const int BOARD_X = 70;
const int BOARD_Y = 110;

const Color BG = {18, 24, 32, 255};
const Color PANEL = {31, 40, 52, 255};
const Color LIGHT = {238, 238, 210, 255};
const Color DARK = {118, 150, 86, 255};
const Color CHESS_GREEN = {83, 125, 80, 255};
const Color TEXT = {235, 239, 245, 255};
const Color MUTED = {155, 166, 181, 255};
const Color HIGHLIGHT = {255, 219, 77, 130};
const Color MOVE_DOT = {40, 180, 90, 160};
const Color DANGER = {220, 60, 60, 180};

enum Screen { MENU, GAME };
Screen screen = MENU;

int minutes = 10;
float whiteTime = 600.0f;
float blackTime = 600.0f;

int selectedRow = -1;
int selectedCol = -1;
bool turnWhite = true;
bool gameOver = false;
char statusMessage[64] = "White to move";

Font chessFont;
bool fontLoaded = false;

// 1. 2d array for board
char board[8][8];

// move data
struct Move {
    int fromR, fromC;
    int toR, toC;
    char movedPiece;
    char capturedPiece;
    bool promoted;
};

// 2. stack for undo (lifo)
struct MoveStack {
    Move arr[400];
    int top;

    MoveStack() {
        top = -1;
    }

    void push(Move m) {
        if (top < 399) {
            arr[++top] = m;
        }
    }

    Move pop() {
        if (top >= 0) {
            return arr[top--];
        }
        return {-1, -1, -1, -1, '.', '.', false};
    }

    bool isEmpty() {
        return top == -1;
    }

    void clear() {
        top = -1;
    }
};

// 4. queue for match replay (fifo)
struct MoveQueue {
    Move arr[400];
    int front;
    int rear;
    int count;

    MoveQueue() {
        front = 0;
        rear = -1;
        count = 0;
    }

    void enqueue(Move m) {
        if (count < 400) {
            rear = (rear + 1) % 400;
            arr[rear] = m;
            count++;
        }
    }

    Move dequeue() {
        if (count > 0) {
            Move m = arr[front];
            front = (front + 1) % 400;
            count--;
            return m;
        }
        return {-1, -1, -1, -1, '.', '.', false};
    }

    bool isEmpty() {
        return count == 0;
    }

    void clear() {
        front = 0;
        rear = -1;
        count = 0;
    }
};

// 5. linked list for move history
struct HistoryNode {
    int moveNum;
    char text[32];
    HistoryNode* next;
};

struct MoveHistoryList {
    HistoryNode* head;
    HistoryNode* tail;
    int totalMoves;

    MoveHistoryList() {
        head = nullptr;
        tail = nullptr;
        totalMoves = 0;
    }

    void addMove(const char* notation) {
        HistoryNode* node = new HistoryNode;
        node->moveNum = ++totalMoves;

        int i = 0;
        while (notation[i] != '\0' && i < 31) {
            node->text[i] = notation[i];
            i++;
        }
        node->text[i] = '\0';
        node->next = nullptr;

        if (head == nullptr) {
            head = node;
            tail = node;
        } else {
            tail->next = node;
            tail = node;
        }
    }

    void removeLast() {
        if (head == nullptr) return;
        if (head == tail) {
            delete head;
            head = nullptr;
            tail = nullptr;
            totalMoves = 0;
            return;
        }
        HistoryNode* curr = head;
        while (curr->next != tail) {
            curr = curr->next;
        }
        delete tail;
        tail = curr;
        tail->next = nullptr;
        totalMoves--;
    }

    void clear() {
        HistoryNode* curr = head;
        while (curr != nullptr) {
            HistoryNode* nextNode = curr->next;
            delete curr;
            curr = nextNode;
        }
        head = nullptr;
        tail = nullptr;
        totalMoves = 0;
    }
};

// ds instances
MoveStack undoStack;
MoveQueue replayQueue;
MoveQueue activeReplayQueue;
MoveHistoryList historyList;

bool isReplaying = false;
float replayTimer = 0.0f;

// captured pieces
char whiteCaptured[32];
int whiteCapCount = 0;
char blackCaptured[32];
int blackCapCount = 0;

bool IsMoveValid(int r1, int c1, int r2, int c2);
bool IsKingInCheck(bool whiteKing);
std::vector<Move> GetLegalMoves(bool forWhite);
void ExecuteMove(Move m, bool record);
void UndoMove();

// helpers and reset
bool IsWhite(char p) {
    return p >= 'A' && p <= 'Z';
}

bool IsBlack(char p) {
    return p >= 'a' && p <= 'z';
}

bool IsSameTeam(char p1, char p2) {
    if (p1 == '.' || p2 == '.') return false;
    return (IsWhite(p1) && IsWhite(p2)) || (IsBlack(p1) && IsBlack(p2));
}

void ResetBoard() {
    const char* initial[8] = {
        "rnbqkbnr",
        "pppppppp",
        "........",
        "........",
        "........",
        "........",
        "PPPPPPPP",
        "RNBQKBNR"
    };

    for (int r = 0; r < 8; r++) {
        for (int c = 0; c < 8; c++) {
            board[r][c] = initial[r][c];
        }
    }

    selectedRow = -1;
    selectedCol = -1;
    turnWhite = true;
    gameOver = false;
    isReplaying = false;
    strcpy(statusMessage, "White to move");

    whiteTime = minutes * 60.0f;
    blackTime = minutes * 60.0f;

    whiteCapCount = 0;
    blackCapCount = 0;
    whiteCaptured[0] = '\0';
    blackCaptured[0] = '\0';

    undoStack.clear();
    replayQueue.clear();
    activeReplayQueue.clear();
    historyList.clear();
}

bool IsPathClear(int r1, int c1, int r2, int c2) {
    int dr = (r2 > r1) ? 1 : ((r2 < r1) ? -1 : 0);
    int dc = (c2 > c1) ? 1 : ((c2 < c1) ? -1 : 0);

    int r = r1 + dr;
    int c = c1 + dc;
    while (r != r2 || c != c2) {
        if (board[r][c] != '.') return false;
        r += dr;
        c += dc;
    }
    return true;
}

// piece move rules
bool IsMoveValid(int r1, int c1, int r2, int c2) {
    if (r1 < 0 || r1 >= 8 || c1 < 0 || c1 >= 8) return false;
    if (r2 < 0 || r2 >= 8 || c2 < 0 || c2 >= 8) return false;
    if (r1 == r2 && c1 == c2) return false;

    char piece = board[r1][c1];
    char target = board[r2][c2];

    if (piece == '.') return false;
    if (IsSameTeam(piece, target)) return false;

    int dr = r2 - r1;
    int dc = c2 - c1;

    switch (piece) {
        case 'P': // white pawn
            if (c1 == c2 && target == '.') {
                if (dr == -1) return true; // 1 step
                if (r1 == 6 && dr == -2 && board[5][c1] == '.') return true; // 2 steps
            } else if (abs(dc) == 1 && dr == -1 && IsBlack(target)) {
                return true; // capture
            }
            return false;

        case 'p': // black pawn
            if (c1 == c2 && target == '.') {
                if (dr == 1) return true; // 1 step
                if (r1 == 1 && dr == 2 && board[2][c1] == '.') return true; // 2 steps
            } else if (abs(dc) == 1 && dr == 1 && IsWhite(target)) {
                return true; // capture
            }
            return false;

        case 'N': case 'n': // knight
            return (abs(dr) == 1 && abs(dc) == 2) || (abs(dr) == 2 && abs(dc) == 1);

        case 'B': case 'b': // bishop
            if (abs(dr) == abs(dc)) {
                return IsPathClear(r1, c1, r2, c2);
            }
            return false;

        case 'R': case 'r': // rook
            if (dr == 0 || dc == 0) {
                return IsPathClear(r1, c1, r2, c2);
            }
            return false;

        case 'Q': case 'q': // queen
            if (abs(dr) == abs(dc) || dr == 0 || dc == 0) {
                return IsPathClear(r1, c1, r2, c2);
            }
            return false;

        case 'K': case 'k': // king
            return abs(dr) <= 1 && abs(dc) <= 1;

        default:
            return false;
    }
}

// check if king in check
bool IsKingInCheck(bool whiteKing) {
    char targetKing = whiteKing ? 'K' : 'k';
    int kingR = -1, kingC = -1;

    for (int r = 0; r < 8; r++) {
        for (int c = 0; c < 8; c++) {
            if (board[r][c] == targetKing) {
                kingR = r;
                kingC = c;
                break;
            }
        }
        if (kingR != -1) break;
    }

    if (kingR == -1) return false;

    // check threats from opponents
    for (int r = 0; r < 8; r++) {
        for (int c = 0; c < 8; c++) {
            char p = board[r][c];
            if (p != '.' && ((whiteKing && IsBlack(p)) || (!whiteKing && IsWhite(p)))) {
                if (IsMoveValid(r, c, kingR, kingC)) {
                    return true;
                }
            }
        }
    }
    return false;
}

// 3. vector for valid moves
std::vector<Move> GetLegalMoves(bool forWhite) {
    std::vector<Move> moves;

    for (int r1 = 0; r1 < 8; r1++) {
        for (int c1 = 0; c1 < 8; c1++) {
            char p = board[r1][c1];
            if (p == '.') continue;
            if (forWhite && !IsWhite(p)) continue;
            if (!forWhite && !IsBlack(p)) continue;

            for (int r2 = 0; r2 < 8; r2++) {
                for (int c2 = 0; c2 < 8; c2++) {
                    if (IsMoveValid(r1, c1, r2, c2)) {
                        char origFrom = board[r1][c1];
                        char origTo = board[r2][c2];

                        board[r2][c2] = origFrom;
                        board[r1][c1] = '.';

                        bool leavesCheck = IsKingInCheck(forWhite);

                        board[r1][c1] = origFrom;
                        board[r2][c2] = origTo;

                        if (!leavesCheck) {
                            bool promo = (origFrom == 'P' && r2 == 0) || (origFrom == 'p' && r2 == 7);
                            moves.push_back({r1, c1, r2, c2, origFrom, origTo, promo});
                        }
                    }
                }
            }
        }
    }
    return moves;
}

// execute move, undo and replay
void ExecuteMove(Move m, bool record) {
    board[m.toR][m.toC] = m.movedPiece;
    board[m.fromR][m.fromC] = '.';

    // pawn promotion
    if (m.movedPiece == 'P' && m.toR == 0) {
        board[m.toR][m.toC] = 'Q';
        m.promoted = true;
    } else if (m.movedPiece == 'p' && m.toR == 7) {
        board[m.toR][m.toC] = 'q';
        m.promoted = true;
    }

    // captures
    if (m.capturedPiece != '.') {
        if (IsWhite(m.movedPiece)) {
            if (whiteCapCount < 30) whiteCaptured[whiteCapCount++] = m.capturedPiece;
            whiteCaptured[whiteCapCount] = '\0';
        } else {
            if (blackCapCount < 30) blackCaptured[blackCapCount++] = m.capturedPiece;
            blackCaptured[blackCapCount] = '\0';
        }
    }

    // push to stack, queue, list
    if (record) {
        undoStack.push(m);      // stack
        replayQueue.enqueue(m);  // queue

        // add to linked list
        char notation[32];
        snprintf(notation, sizeof(notation), "%s: %c%d->%c%d %s",
                 IsWhite(m.movedPiece) ? "W" : "B",
                 'a' + m.fromC, 8 - m.fromR,
                 'a' + m.toC, 8 - m.toR,
                 m.capturedPiece != '.' ? "(x)" : "");
        historyList.addMove(notation);
    }

    // switch turn
    turnWhite = !turnWhite;

    // check game over using vector
    std::vector<Move> nextMoves = GetLegalMoves(turnWhite);

    if (nextMoves.empty()) {
        gameOver = true;
        if (IsKingInCheck(turnWhite)) {
            snprintf(statusMessage, sizeof(statusMessage), "CHECKMATE! %s Wins!", turnWhite ? "Black" : "White");
        } else {
            strcpy(statusMessage, "STALEMATE! Game is a Draw.");
        }
    } else if (IsKingInCheck(turnWhite)) {
        snprintf(statusMessage, sizeof(statusMessage), "%s King in CHECK!", turnWhite ? "White" : "Black");
    } else {
        snprintf(statusMessage, sizeof(statusMessage), "%s to move", turnWhite ? "White" : "Black");
    }
}

void UndoMove() {
    if (undoStack.isEmpty() || isReplaying) return;

    Move m = undoStack.pop();
    board[m.fromR][m.fromC] = m.promoted ? (IsWhite(m.movedPiece) ? 'P' : 'p') : m.movedPiece;
    board[m.toR][m.toC] = m.capturedPiece;

    if (m.capturedPiece != '.') {
        if (IsWhite(m.movedPiece) && whiteCapCount > 0) {
            whiteCaptured[--whiteCapCount] = '\0';
        } else if (!IsWhite(m.movedPiece) && blackCapCount > 0) {
            blackCaptured[--blackCapCount] = '\0';
        }
    }

    historyList.removeLast();
    turnWhite = !turnWhite;
    gameOver = false;
    snprintf(statusMessage, sizeof(statusMessage), "%s to move (Undo)", turnWhite ? "White" : "Black");
}

void StartReplay() {
    if (replayQueue.isEmpty()) return;

    // reset board to start
    const char* initial[8] = {
        "rnbqkbnr", "pppppppp",
        "........", "........",
        "........", "........",
        "PPPPPPPP", "RNBQKBNR"
    };
    for (int r = 0; r < 8; r++)
        for (int c = 0; c < 8; c++)
            board[r][c] = initial[r][c];

    whiteCapCount = 0;
    blackCapCount = 0;
    whiteCaptured[0] = '\0';
    blackCaptured[0] = '\0';

    activeReplayQueue = replayQueue;
    isReplaying = true;
    replayTimer = 0.0f;
    turnWhite = true;
    gameOver = false;
    strcpy(statusMessage, "Replaying match...");
}

// ui and drawing
bool Button(Rectangle rect, const char* label, Color color) {
    Vector2 mouse = GetMousePosition();
    bool hover = CheckCollisionPointRec(mouse, rect);

    DrawRectangleRounded(rect, 0.14f, 8,
                         hover ? ColorBrightness(color, 0.2f) : color);

    int fontSize = 20;
    int textWidth = MeasureText(label, fontSize);

    DrawText(label,
        (int)(rect.x + (rect.width - textWidth) / 2),
        (int)(rect.y + (rect.height - fontSize) / 2),
        fontSize, WHITE);

    return hover && IsMouseButtonPressed(MOUSE_BUTTON_LEFT);
}

void DrawMenu() {
    DrawText("CHESS", WIDTH / 2 - 100, 140, 65, TEXT);
    DrawText("A TWO-PLAYER DATA STRUCTURES PROJECT", WIDTH / 2 - 230, 220, 21, MUTED);

    DrawRectangleRounded({365, 290, 430, 360}, 0.06f, 12, PANEL);
    DrawText("LOCAL TWO-PLAYER", 475, 330, 24, TEXT);

    if (Button({410, 395, 340, 65}, "START GAME", CHESS_GREEN)) {
        screen = GAME;
        ResetBoard();
    }

    DrawText("TIME CONTROL", 515, 495, 18, MUTED);

    if (Button({430, 535, 90, 40}, "5 MIN", minutes == 5 ? CHESS_GREEN : DARKGRAY))
        minutes = 5;

    if (Button({535, 535, 90, 40}, "10 MIN", minutes == 10 ? CHESS_GREEN : DARKGRAY))
        minutes = 10;

    if (Button({640, 535, 90, 40}, "15 MIN", minutes == 15 ? CHESS_GREEN : DARKGRAY))
        minutes = 15;

    DrawText("DS: 2D ARRAY | STACK | VECTOR | QUEUE | LINKED LIST", 325, 705, 18, CHESS_GREEN);
}

int PieceCodepoint(char p) {
    switch (p) {
        case 'K': return 0x2654;
        case 'Q': return 0x2655;
        case 'R': return 0x2656;
        case 'B': return 0x2657;
        case 'N': return 0x2658;
        case 'P': return 0x2659;
        case 'k': return 0x265A;
        case 'q': return 0x265B;
        case 'r': return 0x265C;
        case 'b': return 0x265D;
        case 'n': return 0x265E;
        case 'p': return 0x265F;
        default: return 0;
    }
}

void DrawPiece(char piece, int x, int y) {
    if (piece == '.') return;

    bool white = IsWhite(piece);

    if (fontLoaded) {
        int cp = PieceCodepoint(piece);
        int byteSize = 0;
        const char* str = CodepointToUTF8(cp, &byteSize);
        Vector2 size = MeasureTextEx(chessFont, str, 62, 0);

        Vector2 pos = {
            x + (CELL - size.x) / 2,
            y + (CELL - size.y) / 2 - 3
        };

        DrawTextCodepoint(chessFont, cp, {pos.x + 2, pos.y + 2}, 62, white ? BLACK : LIGHTGRAY);
        DrawTextCodepoint(chessFont, cp, pos, 62, white ? RAYWHITE : Color{25, 30, 38, 255});
    } else {
        char label[2] = {piece, '\0'};
        DrawCircle(x + CELL / 2, y + CELL / 2, 26, white ? RAYWHITE : BLACK);
        DrawText(label, x + 29, y + 24, 28, white ? BLACK : WHITE);
    }
}

void DrawChessboard() {
    for (int r = 0; r < 8; r++) {
        for (int c = 0; c < 8; c++) {
            int x = BOARD_X + c * CELL;
            int y = BOARD_Y + r * CELL;

            Color tileColor = (r + c) % 2 == 0 ? LIGHT : DARK;
            DrawRectangle(x, y, CELL, CELL, tileColor);

            // show check
            if ((board[r][c] == 'K' && turnWhite && IsKingInCheck(true)) ||
                (board[r][c] == 'k' && !turnWhite && IsKingInCheck(false))) {
                DrawRectangle(x, y, CELL, CELL, DANGER);
            }

            // selected square
            if (r == selectedRow && c == selectedCol) {
                DrawRectangle(x, y, CELL, CELL, HIGHLIGHT);
            }

            // show legal dots
            if (selectedRow != -1 && selectedCol != -1) {
                if (IsMoveValid(selectedRow, selectedCol, r, c)) {
                    char origFrom = board[selectedRow][selectedCol];
                    char origTo = board[r][c];
                    board[r][c] = origFrom;
                    board[selectedRow][selectedCol] = '.';
                    bool safe = !IsKingInCheck(IsWhite(origFrom));
                    board[selectedRow][selectedCol] = origFrom;
                    board[r][c] = origTo;

                    if (safe) {
                        if (board[r][c] == '.') {
                            DrawCircle(x + CELL / 2, y + CELL / 2, 11, MOVE_DOT);
                        } else {
                            DrawRectangleLinesEx(Rectangle{(float)x, (float)y, (float)CELL, (float)CELL}, 4, MOVE_DOT);
                        }
                    }
                }
            }

            DrawPiece(board[r][c], x, y);

            // board notation
            if (c == 0) {
                DrawText(TextFormat("%d", 8 - r), x + 4, y + 4, 15,
                         (r + c) % 2 == 0 ? DARK : LIGHT);
            }
            if (r == 7) {
                DrawText(TextFormat("%c", 'a' + c), x + CELL - 16, y + CELL - 20, 15,
                         (r + c) % 2 == 0 ? DARK : LIGHT);
            }
        }
    }
}

void DrawPlayerBox(const char* name, int y, bool isWhitePlayer, float timeLeft) {
    bool active = (isWhitePlayer == turnWhite) && !gameOver;

    DrawCircle(92, y + 20, 19, active ? CHESS_GREEN : DARKGRAY);
    DrawText(name, 130, y + 5, 22, TEXT);

    const char* caps = isWhitePlayer ? whiteCaptured : blackCaptured;
    if (strlen(caps) > 0) {
        DrawText(TextFormat("Captures: %s", caps), 130, y + 32, 16, MUTED);
    } else {
        DrawText("Captures: None", 130, y + 32, 16, MUTED);
    }

    // timer
    int m = (int)timeLeft / 60;
    int s = (int)timeLeft % 60;
    DrawRectangleRounded({550, (float)y, 128, 45}, 0.12f, 8, active ? CHESS_GREEN : PANEL);
    DrawText(TextFormat("%02d:%02d", m, s), 567, y + 8, 29, WHITE);
}

void DrawSidebar() {
    int x = 725;

    DrawRectangleRounded({(float)x, 110, 385, 608}, 0.035f, 10, PANEL);

    DrawText("GAME INFO", x + 25, 130, 24, TEXT);
    DrawText("Two-Player Chess (Local)", x + 25, 165, 18, MUTED);
    DrawText(statusMessage, x + 25, 195, 20, turnWhite ? LIGHTGRAY : RAYWHITE);

    DrawLine(x + 25, 230, x + 360, 230, DARKGRAY);

    // move history from linked list
    DrawText(TextFormat("MOVE HISTORY (%d)", historyList.totalMoves), x + 25, 245, 20, TEXT);

    if (historyList.head == nullptr) {
        DrawText("No moves yet", x + 25, 280, 17, MUTED);
    } else {
        HistoryNode* curr = historyList.head;
        int skip = (historyList.totalMoves > 7) ? (historyList.totalMoves - 7) : 0;
        while (skip-- > 0 && curr != nullptr) {
            curr = curr->next;
        }

        int lineY = 280;
        while (curr != nullptr && lineY < 450) {
            DrawText(TextFormat("%d. %s", curr->moveNum, curr->text), x + 25, lineY, 17, TEXT);
            lineY += 24;
            curr = curr->next;
        }
    }

    DrawLine(x + 25, 455, x + 360, 455, DARKGRAY);

    // undo using stack
    if (Button({(float)x + 25, 470, 160, 42}, "UNDO (Stack)", Color{60, 75, 95, 255})) {
        if (!undoStack.isEmpty() && !isReplaying) {
            UndoMove();
        }
    }

    // replay using queue
    const char* replayLabel = isReplaying ? "STOP REPLAY" : "REPLAY (Queue)";
    Color replayColor = isReplaying ? Color{160, 60, 60, 255} : Color{80, 110, 80, 255};
    if (Button({(float)x + 200, 470, 160, 42}, replayLabel, replayColor)) {
        if (isReplaying) {
            isReplaying = false;
            strcpy(statusMessage, "Replay stopped.");
        } else {
            StartReplay();
        }
    }

    if (Button({(float)x + 25, 525, 335, 42}, "NEW GAME", CHESS_GREEN)) {
        ResetBoard();
    }

    if (Button({(float)x + 25, 580, 335, 42}, "MAIN MENU", Color{50, 60, 75, 255})) {
        screen = MENU;
    }

    DrawText("DS: 2D Array | Stack | Vector | Queue | List", x + 22, 680, 14, MUTED);
}

void HandleBoardInput() {
    if (gameOver || isReplaying) return;

    if (!IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) return;

    Vector2 mouse = GetMousePosition();

    if (mouse.x < BOARD_X || mouse.x >= BOARD_X + 8 * CELL ||
        mouse.y < BOARD_Y || mouse.y >= BOARD_Y + 8 * CELL) {
        return;
    }

    int clickedCol = (int)(mouse.x - BOARD_X) / CELL;
    int clickedRow = (int)(mouse.y - BOARD_Y) / CELL;

    if (selectedRow == -1 && selectedCol == -1) {
        // select piece
        char p = board[clickedRow][clickedCol];
        if (p != '.' && ((turnWhite && IsWhite(p)) || (!turnWhite && IsBlack(p)))) {
            selectedRow = clickedRow;
            selectedCol = clickedCol;
        }
    } else {
        // move to target
        if (selectedRow == clickedRow && selectedCol == clickedCol) {
            selectedRow = -1;
            selectedCol = -1;
            return;
        }

        char targetPiece = board[clickedRow][clickedCol];
        if (targetPiece != '.' && IsSameTeam(board[selectedRow][selectedCol], targetPiece)) {
            selectedRow = clickedRow;
            selectedCol = clickedCol;
            return;
        }

        if (IsMoveValid(selectedRow, selectedCol, clickedRow, clickedCol)) {
            char origFrom = board[selectedRow][selectedCol];
            char origTo = board[clickedRow][clickedCol];
            board[clickedRow][clickedCol] = origFrom;
            board[selectedRow][selectedCol] = '.';

            bool leavesInCheck = IsKingInCheck(IsWhite(origFrom));

            board[selectedRow][selectedCol] = origFrom;
            board[clickedRow][clickedCol] = origTo;

            if (!leavesInCheck) {
                Move m = {
                    selectedRow, selectedCol,
                    clickedRow, clickedCol,
                    board[selectedRow][selectedCol],
                    board[clickedRow][clickedCol],
                    false
                };
                ExecuteMove(m, true);
            }
        }

        selectedRow = -1;
        selectedCol = -1;
    }
}

void UpdateClocks() {
    if (gameOver || isReplaying || screen != GAME) return;

    float dt = GetFrameTime();
    if (turnWhite) {
        whiteTime -= dt;
        if (whiteTime <= 0) {
            whiteTime = 0;
            gameOver = true;
            strcpy(statusMessage, "White out of time! Black Wins!");
        }
    } else {
        blackTime -= dt;
        if (blackTime <= 0) {
            blackTime = 0;
            gameOver = true;
            strcpy(statusMessage, "Black out of time! White Wins!");
        }
    }
}

void UpdateReplay() {
    if (!isReplaying) return;

    replayTimer += GetFrameTime();
    if (replayTimer >= 0.8f) {
        replayTimer = 0.0f;
        if (!activeReplayQueue.isEmpty()) {
            Move m = activeReplayQueue.dequeue();
            ExecuteMove(m, false);
        } else {
            isReplaying = false;
            strcpy(statusMessage, "Replay Finished.");
        }
    }
}

void DrawGame() {
    DrawText("CHESS", 70, 15, 37, TEXT);
    DrawText("LOCAL TWO-PLAYER", 725, 30, 20, MUTED);

    DrawPlayerBox("Player 2 (Black)", 54, false, blackTime);
    DrawChessboard();
    DrawPlayerBox("Player 1 (White)", 732, true, whiteTime);

    DrawSidebar();

    if (isReplaying) {
        DrawRectangle(WIDTH / 2 - 130, 20, 260, 40, Color{200, 100, 20, 220});
        DrawText("REPLAY IN PROGRESS...", WIDTH / 2 - 110, 30, 18, WHITE);
    }
}

// main loop
int main() {
    InitWindow(WIDTH, HEIGHT, "Chess | Muhammad Yasir (25k-0796)");
    SetTargetFPS(60);

    const char* fontPath = "C:/Windows/Fonts/seguisym.ttf";
    int codepoints[12];
    for (int i = 0; i < 12; i++) {
        codepoints[i] = 0x2654 + i;
    }

    if (FileExists(fontPath)) {
        chessFont = LoadFontEx(fontPath, 80, codepoints, 12);
        fontLoaded = (chessFont.texture.id != 0);
    }

    ResetBoard();

    while (!WindowShouldClose()) {
        if (screen == GAME) {
            UpdateClocks();
            UpdateReplay();
            HandleBoardInput();

            if (IsKeyPressed(KEY_ESCAPE)) {
                screen = MENU;
            }
        }

        BeginDrawing();
        ClearBackground(BG);

        if (screen == MENU) {
            DrawMenu();
        } else {
            DrawGame();
        }

        EndDrawing();
    }

    historyList.clear();

    if (fontLoaded) {
        UnloadFont(chessFont);
    }

    CloseWindow();
    return 0;
}
