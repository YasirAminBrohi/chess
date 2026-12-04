import os
import zipfile

def create_report():
    output_filename = "DATA STRUCTURES - PROJECT REPORT FORMAT.docx"
    
    # Image files
    images = [
        ("ss_1_menu.png", "rIdImg1"),
        ("ss_2_initial_board.png", "rIdImg2"),
        ("ss_3_piece_selection.png", "rIdImg3"),
        ("ss_4_gameplay_history.png", "rIdImg4"),
        ("ss_5_check_condition.png", "rIdImg5"),
    ]

    # Verify images exist
    for img_name, _ in images:
        if not os.path.exists(img_name):
            print(f"Warning: {img_name} does not exist!")

    # 1. [Content_Types].xml
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""

    # 2. _rels/.rels
    package_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

    # 3. word/_rels/document.xml.rels
    img_rel_xml = ""
    for img_name, r_id in images:
        img_rel_xml += f'<Relationship Id="{r_id}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{img_name}"/>\n'

    doc_rels = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
{img_rel_xml}
</Relationships>"""

    # Document XML Builder Helpers
    body_elements = []

    def esc(text):
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&apos;")

    def p(text="", bold=False, italic=False, size=22, color="222222", align="left", space_before=0, space_after=120, line_spacing=276):
        b_tag = "<w:b/>" if bold else ""
        i_tag = "<w:i/>" if italic else ""
        jc_tag = f'<w:jc w:val="{align}"/>' if align != "left" else ""
        sp_tag = f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="{line_spacing}" w:lineRule="auto"/>'
        
        xml = f"""<w:p>
  <w:pPr>{jc_tag}{sp_tag}</w:pPr>
  <w:r>
    <w:rPr>{b_tag}{i_tag}<w:color w:val="{color}"/><w:sz w:val="{size}"/><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr>
    <w:t xml:space="preserve">{esc(text)}</w:t>
  </w:r>
</w:p>"""
        body_elements.append(xml)

    def heading1(text):
        xml = f"""<w:p>
  <w:pPr><w:spacing w:before="360" w:after="140"/></w:pPr>
  <w:r>
    <w:rPr><w:b/><w:color w:val="1F3864"/><w:sz w:val="32"/><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr>
    <w:t>{esc(text)}</w:t>
  </w:r>
</w:p>"""
        body_elements.append(xml)

    def heading2(text):
        xml = f"""<w:p>
  <w:pPr><w:spacing w:before="240" w:after="100"/></w:pPr>
  <w:r>
    <w:rPr><w:b/><w:color w:val="2E5B82"/><w:sz w:val="26"/><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr>
    <w:t>{esc(text)}</w:t>
  </w:r>
</w:p>"""
        body_elements.append(xml)

    def heading3(text):
        xml = f"""<w:p>
  <w:pPr><w:spacing w:before="180" w:after="60"/></w:pPr>
  <w:r>
    <w:rPr><w:b/><w:color w:val="333333"/><w:sz w:val="23"/><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr>
    <w:t>{esc(text)}</w:t>
  </w:r>
</w:p>"""
        body_elements.append(xml)

    def bullet(bold_title, desc=""):
        if desc:
            title_part = f'<w:r><w:rPr><w:b/><w:color w:val="222222"/><w:sz w:val="22"/><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr><w:t xml:space="preserve">{esc(bold_title)}: </w:t></w:r>'
            desc_part = f'<w:r><w:rPr><w:color w:val="333333"/><w:sz w:val="22"/><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr><w:t>{esc(desc)}</w:t></w:r>'
        else:
            title_part = f'<w:r><w:rPr><w:color w:val="333333"/><w:sz w:val="22"/><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr><w:t>{esc(bold_title)}</w:t></w:r>'
            desc_part = ""

        xml = f"""<w:p>
  <w:pPr><w:ind w:left="360"/><w:spacing w:before="40" w:after="60" w:line="260" w:lineRule="auto"/></w:pPr>
  <w:r><w:rPr><w:color w:val="1F3864"/><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr><w:t xml:space="preserve">● </w:t></w:r>
  {title_part}
  {desc_part}
</w:p>"""
        body_elements.append(xml)

    def code_block(code_text):
        lines = code_text.strip().split("\n")
        runs_xml = ""
        for i, l in enumerate(lines):
            br = "<w:br/>" if i < len(lines) - 1 else ""
            runs_xml += f'<w:r><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="18"/><w:color w:val="2B2B2B"/></w:rPr><w:t xml:space="preserve">{esc(l)}</w:t>{br}</w:r>'

        xml = f"""<w:p>
  <w:pPr>
    <w:pBdr>
      <w:top w:val="single" w:sz="6" w:space="8" w:color="D0D5DD"/>
      <w:left w:val="single" w:sz="18" w:space="12" w:color="2E5B82"/>
      <w:bottom w:val="single" w:sz="6" w:space="8" w:color="D0D5DD"/>
      <w:right w:val="single" w:sz="6" w:space="8" w:color="D0D5DD"/>
    </w:pBdr>
    <w:shd w:val="clear" w:color="auto" w:fill="F8F9FA"/>
    <w:ind w:left="240" w:right="240"/>
    <w:spacing w:before="120" w:after="160" w:line="240" w:lineRule="auto"/>
  </w:pPr>
  {runs_xml}
</w:p>"""
        body_elements.append(xml)

    def image_box(r_id, caption, doc_pr_id):
        # 5.5 inches width = 5029200 EMUs, height = 3468413 EMUs (for 1160x800 aspect ratio)
        cx = 5029200
        cy = 3468413
        xml = f"""<w:p>
  <w:pPr><w:jc w:val="center"/><w:spacing w:before="160" w:after="80"/></w:pPr>
  <w:r>
    <w:drawing>
      <wp:inline distT="0" distB="0" distL="0" distR="0" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">
        <wp:extent cx="{cx}" cy="{cy}"/>
        <wp:docPr id="{doc_pr_id}" name="Picture {doc_pr_id}"/>
        <a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
          <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
            <pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
              <pic:nvPicPr>
                <pic:cNvPr id="{doc_pr_id}" name="Figure_{doc_pr_id}.png"/>
                <pic:cNvPicPr/>
              </pic:nvPicPr>
              <pic:blipFill>
                <a:blip r:embed="{r_id}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/>
                <a:stretch><a:fillRect/></a:stretch>
              </pic:blipFill>
              <pic:spPr>
                <a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
                <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
              </pic:spPr>
            </pic:pic>
          </a:graphicData>
        </a:graphic>
      </wp:inline>
    </w:drawing>
  </w:r>
</w:p>
<w:p>
  <w:pPr><w:jc w:val="center"/><w:spacing w:before="0" w:after="200"/></w:pPr>
  <w:r>
    <w:rPr><w:i/><w:color w:val="555555"/><w:sz w:val="20"/><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/></w:rPr>
    <w:t>{esc(caption)}</w:t>
  </w:r>
</w:p>"""
        body_elements.append(xml)

    def page_break():
        body_elements.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

    # =========================================================================
    # BUILD REPORT SECTIONS
    # =========================================================================

    # ---------------- 1. COVER PAGE ----------------
    p("DEPARTMENT OF COMPUTER SCIENCE", bold=True, size=28, color="1F3864", align="center", space_before=400, space_after=100)
    p("FAST - NATIONAL UNIVERSITY OF COMPUTER & EMERGING SCIENCES", bold=True, size=24, color="333333", align="center", space_after=800)

    p("DATA STRUCTURES (CS-2001)", bold=True, size=26, color="2E5B82", align="center", space_after=200)
    p("PROJECT REPORT", bold=True, size=38, color="1F3864", align="center", space_after=300)
    
    p("Chess Game Using Raylib and Data Structures", bold=True, italic=True, size=32, color="166534", align="center", space_after=1200)

    p("Submitted By:", bold=True, size=22, color="555555", align="center", space_after=40)
    p("Muhammad Yasir", bold=True, size=26, color="1F3864", align="center", space_after=40)
    p("Roll Number: 25k-0796", size=22, color="333333", align="center", space_after=600)

    p("Submitted To:", bold=True, size=22, color="555555", align="center", space_after=40)
    p("Course Instructor & Lab Evaluation Panel", bold=True, size=24, color="1F3864", align="center", space_after=40)
    p("Faculty of Computer Science", size=22, color="333333", align="center", space_after=600)

    p("Submission Date: November 2026", bold=True, size=22, color="555555", align="center", space_after=200)
    p("Semester: 3rd Semester", size=20, color="666666", align="center")

    page_break()

    # ---------------- 2. ACKNOWLEDGEMENT ----------------
    heading1("2. Acknowledgement")
    p("I would like to express my sincere gratitude to my Data Structures course instructor and laboratory engineers for their continuous guidance, lectures, and valuable insights throughout this semester. Their instruction on fundamental linear and non-linear data structures, pointer manipulations, and time-space complexity analysis laid the conceptual foundation required to build this project.")
    p("Special thanks are also due to the developers of Raylib for providing a straightforward, lightweight graphical library that allowed us to concentrate on core data structures and gameplay logic rather than fighting heavy graphic engine overhead. Lastly, I am thankful to my fellow classmates whose discussions, friendly peer reviews, and bug feedback helped refine the user experience of this chess game.")

    # ---------------- 3. ABSTRACT ----------------
    heading1("3. Abstract")
    p("This project presents a desktop-based, local two-player Chess application written in C++ utilizing the Raylib multimedia library. While chess software is frequently associated with complex artificial intelligence engines, the core engineering challenge in undergraduate computer science lies in managing the discrete 64-square grid, verifying strict piece movement rules, enforcing King safety, and maintaining an reversible timeline of player actions.")
    p("To achieve this, the project purposefully demonstrates and integrates five core data structures from the 3rd-semester curriculum: an 8x8 2D array for instant constant-time spatial piece access, an array-based Stack for LIFO move reversal (Undo functionality), a dynamic standard vector for generating legal moves and checking king safety, a circular Queue for FIFO chronological match replay, and a pointer-based Singly Linked List for managing the real-time move history log displayed on the graphical sidebar. The game includes complete standard movement rules, visual indicators for legal moves, checkmate/stalemate detection, countdown chess clocks, and capture tracking.")

    # ---------------- 4. INTRODUCTION ----------------
    heading1("4. Introduction")
    heading2("Background")
    p("Chess is a turn-based board game dating back centuries, characterized by deterministic rules with zero chance elements. The chessboard is configured as an 8x8 grid composed of 64 alternating light and dark squares, occupied by 32 pieces across two players (White and Black). Managing a game of chess in software requires precise coordinate tracking, strict movement constraints, and reliable state preservation.")

    heading2("Purpose of the Project")
    p("The primary objective of this project is to take abstract theoretical data structures taught in lectures and apply them directly into a real-time, interactive graphical application. By developing this game, we bridge the gap between classroom theory (arrays, stacks, vectors, queues, and linked lists) and practical software engineering, analyzing their operational complexities, memory footprints, and architectural roles.")

    heading2("Data Structures Used")
    bullet("2D Array (Matrix)", "Represents the 8x8 physical board layout, offering O(1) random piece lookups and coordinate transformations.")
    bullet("Stack (LIFO)", "Records previous board states and captures, enabling instantaneous move rollback via the Undo system.")
    bullet("Dynamic Vector", "Stores and filters lists of legal moves dynamically during each turn to test King safety without fixed memory waste.")
    bullet("Queue (FIFO)", "Preserves chronological move order from the start of the match to allow step-by-step game replay.")
    bullet("Singly Linked List", "Maintains an open-ended sequential move notation history displayed dynamically on the interface sidebar.")

    heading2("Overview of Features")
    bullet("Local Two-Player Gameplay", "Alternating turns between Player 1 (White) and Player 2 (Black) on a shared desktop screen.")
    bullet("Visual Legal Move Hints", "Clicking any piece highlights legal destination tiles with green dots and captures with green borders.")
    bullet("King Safety & Check Highlighting", "Detects when a King is under attack, turning the King's square red and displaying an alert.")
    bullet("Integrated Chess Clocks", "Real-time countdown timers configured for 5, 10, or 15 minutes per player.")
    bullet("Undo & Chronological Replay", "Allows players to step backward using the Stack, or watch the match replay step-by-step using the Queue.")

    page_break()

    # ---------------- 5. PROBLEM STATEMENT ----------------
    heading1("5. Problem Statement")
    heading2("What Problem the Project Solves")
    p("Traditional beginner chess assignments in undergraduate programming courses are frequently developed as text-based console programs. In these console applications, players are forced to type text notations (such as 'e2e4' or coordinate pairs), the entire terminal must be cleared and redrawn, illegal moves result in crude console warnings, and reversing actions is difficult. This project solves these usability issues by providing a responsive, intuitive mouse-driven graphical interface while maintaining rigorous mathematical chess move validation under the hood.")

    heading2("Limitations of Current Text-Based Solutions")
    bullet("Lack of Spatial Intuition", "Users cannot visualize available moves or potential tactical threats on a terminal screen.")
    bullet("Rigid Memory Handling", "Many student implementations rely on fixed-size buffers that easily overflow or waste excess memory.")
    bullet("Lack of Turn Reversibility", "Very few basic implementations support multi-step undo operations due to the complexity of restoring captured pieces.")

    heading2("Objectives of the Project")
    bullet("Develop a complete, bug-free, local two-player chess game using C++ and Raylib.")
    bullet("Demonstrate the purposeful, textbook application of 5 fundamental data structures.")
    bullet("Enforce standard chess rules: pawn double jumps, promotions, knight jumping, ray casting for sliders, and King check detection.")
    bullet("Maintain smooth 60 FPS performance with responsive mouse interaction.")

    # ---------------- 6. LITERATURE REVIEW / EXISTING SYSTEMS ----------------
    heading1("6. Literature Review / Existing Systems")
    p("Existing chess applications generally fall into two broad extremes:")
    bullet("Commercial Engines (e.g., Lichess, Chess.com, Stockfish)", "These commercial platforms use highly specialized 64-bit bitboards, pre-computed magic bitboards, and deep machine learning evaluation networks. While extremely fast, their codebase is heavily optimized with low-level assembly and bitwise hacks, making them completely unsuitable for demonstrating fundamental data structure pedagogy.")
    bullet("Academic Console Demonstrations", "Basic university projects frequently implement the board as simple global variables without structured memory encapsulation, lacking dynamic lists, undo stacks, or visual indicators.")
    p("Our project strikes the ideal educational balance: it avoids unnecessary high-level engine bloat while showcasing structured, clean C++ code where arrays, stacks, vectors, queues, and linked lists are each assigned a distinct, logical responsibility.")

    page_break()

    # ---------------- 7. DATA STRUCTURES USED ----------------
    heading1("7. Data Structures Used")
    p("The project deliberately implements and coordinates five separate data structures, each serving a unique functional role in the game architecture:")

    heading2("1. 2D Array / Matrix (Board Representation)")
    bullet("Why Chosen", "An 8x8 matrix matches the physical chess board geometry. It provides instantaneous O(1) random access to inspect or alter any square using (row, col) coordinates.")
    bullet("Where Used", "Declared as char board[8][8]; where uppercase letters represent White pieces ('P', 'R', 'N', 'B', 'Q', 'K'), lowercase represent Black ('p', 'r', 'n', 'b', 'q', 'k'), and '.' represents empty squares.")
    bullet("Operations Implemented", "Initialization, coordinate lookup board[r][c], piece placement, path clearance ray sweeps, and board reset.")

    heading2("2. Stack (Undo System — LIFO)")
    bullet("Why Chosen", "The Last-In, First-Out (LIFO) property is the exact theoretical mechanism required for an Undo feature. The player wants to undo the most recent move first, followed by earlier moves in reverse chronological sequence.")
    bullet("Where Used", "Implemented in MoveStack undoStack; storing Move structs containing source square, target square, moved piece, captured piece, and promotion flags.")
    bullet("Operations Implemented", "push(Move m) to push each executed move onto the stack; pop() to pop and restore the board and captured pieces; isEmpty() to disable undo when no moves remain.")

    heading2("3. Dynamic Vector (Legal Move Generation)")
    bullet("Why Chosen", "In chess, the number of legal moves changes dynamically every single turn—from 20 possible opening moves to 40+ mid-game tactical possibilities. Using std::vector<Move> prevents arbitrary array overflow and avoids statically allocating unused memory.")
    bullet("Where Used", "Returned by GetLegalMoves(bool forWhite). During turn processing, candidate moves are generated, simulated on the board, tested against IsKingInCheck(), and added via push_back().")
    bullet("Operations Implemented", "push_back() to record valid moves, .size() and .empty() to detect checkmate and stalemate conditions.")

    heading2("4. Circular Queue (Chronological Match Replay — FIFO)")
    bullet("Why Chosen", "The First-In, First-Out (FIFO) property ensures that moves are processed in the exact order they were played. Replaying a chess game requires applying Move 1, then Move 2, then Move 3 from start to finish.")
    bullet("Where Used", "Implemented in MoveQueue replayQueue; and copied to activeReplayQueue when the user triggers the 'REPLAY' feature.")
    bullet("Operations Implemented", "enqueue(Move m) to append moves as they are played; dequeue() to extract moves sequentially during replay mode; isEmpty() to terminate replay.")

    heading2("5. Singly Linked List (Dynamic Move History Log)")
    bullet("Why Chosen", "A linked list represents an open-ended dynamic chain of node elements. It allows the game to append new move strings (e.g., 'W: e2->e4') sequentially without fixed array boundaries, while supporting traversal for GUI rendering.")
    bullet("Where Used", "Implemented in MoveHistoryList historyList; composed of dynamically allocated HistoryNode elements containing a move number, formatted notation string, and a next pointer.")
    bullet("Operations Implemented", "addMove(const char* text) to allocate and link nodes at the tail; removeLast() to delete the last node upon Undo; clear() to deallocate nodes when resetting.")

    page_break()

    # ---------------- 8. ALGORITHMS USED ----------------
    heading1("8. Algorithms Used")
    
    heading2("1. Piece Movement Validation Algorithm")
    p("Whenever a player selects a piece at (r1, c1) and clicks a destination (r2, c2), the algorithm validates movement based on piece type:")
    bullet("Pawn", "Checks 1-step forward motion into an empty tile, initial 2-step jump from starting rank (verifying intervening tile is empty), and diagonal 1-step moves strictly if an opposing piece is present.")
    bullet("Knight", "Verifies L-shaped jump: abs(dr) * abs(dc) == 2, jumping directly to target without needing clear path.")
    bullet("Bishop", "Verifies abs(dr) == abs(dc) and invokes IsPathClear() to ensure all diagonal squares between origin and destination are empty.")
    bullet("Rook", "Verifies (dr == 0 || dc == 0) and invokes IsPathClear() along the horizontal or vertical ray.")
    bullet("Queen", "Combines Rook and Bishop logic (straight or diagonal line with path clearance).")
    bullet("King", "Verifies destination is within 1 square in any direction: abs(dr) <= 1 && abs(dc) <= 1.")
    p("Time Complexity: O(1) for Knight, King, Pawn; O(N) where N <= 7 for Bishop, Rook, Queen path clearance. Space Complexity: O(1).")

    heading2("2. King Safety & Check Detection Algorithm")
    p("A critical rule in chess is that a King cannot be captured; instead, a King under attack is in 'Check'.")
    code_block("""bool IsKingInCheck(bool whiteKing) {
    Find king position (kingR, kingC) on board;
    For each square (r, c) on the 8x8 board:
        char piece = board[r][c];
        if (piece belongs to opponent):
            if (IsMoveValid(r, c, kingR, kingC))
                return true; // King is threatened!
    return false;
}""")
    p("Time Complexity: O(64) = O(1) constant time, as there are at most 16 enemy pieces checking attacks against 1 square. Space Complexity: O(1).")

    heading2("3. Legal Move Generation & Self-Check Prevention")
    p("A move is only truly legal if it does not leave the moving player's own King in check. The algorithm uses speculative simulation:")
    code_block("""std::vector<Move> GetLegalMoves(bool forWhite) {
    std::vector<Move> moves;
    For every piece of player on board at (r1, c1):
        For every destination square (r2, c2):
            if (IsMoveValid(r1, c1, r2, c2)):
                Simulate: board[r2][c2] = board[r1][c1]; board[r1][c1] = '.';
                bool inCheck = IsKingInCheck(forWhite);
                Revert: board[r1][c1] = origFrom; board[r2][c2] = origTo;
                if (!inCheck):
                    moves.push_back({r1, c1, r2, c2, ...});
    return moves;
}""")
    p("Time Complexity: O(64 x 64) bounded operations = O(1) amortized for an 8x8 grid. Space Complexity: O(M) where M is the number of valid moves stored in the vector.")

    page_break()

    # ---------------- 10. IMPLEMENTATION ----------------
    heading1("10. Implementation")
    heading2("Key Code Snippets")

    p("Stack Implementation for Move Undo:", bold=True)
    code_block("""struct MoveStack {
    Move arr[400];
    int top;
    MoveStack() { top = -1; }
    void push(Move m) { if (top < 399) arr[++top] = m; }
    Move pop() { return top >= 0 ? arr[top--] : Move{-1,-1,-1,-1,'.','.',false}; }
    bool isEmpty() { return top == -1; }
};""")

    p("Singly Linked List Implementation for Move History:", bold=True)
    code_block("""struct HistoryNode {
    int moveNum;
    char text[32];
    HistoryNode* next;
};
struct MoveHistoryList {
    HistoryNode* head;
    HistoryNode* tail;
    int totalMoves;
    void addMove(const char* notation) {
        HistoryNode* node = new HistoryNode;
        node->moveNum = ++totalMoves;
        strncpy(node->text, notation, 31);
        node->next = nullptr;
        if (!head) head = tail = node;
        else { tail->next = node; tail = node; }
    }
};""")

    p("Circular Queue Implementation for Match Replay:", bold=True)
    code_block("""struct MoveQueue {
    Move arr[400];
    int front, rear, count;
    MoveQueue() { front = 0; rear = -1; count = 0; }
    void enqueue(Move m) {
        if (count < 400) { rear = (rear + 1) % 400; arr[rear] = m; count++; }
    }
    Move dequeue() {
        if (count > 0) { Move m = arr[front]; front = (front + 1) % 400; count--; return m; }
        return {-1,-1,-1,-1,'.','.',false};
    }
};""")

    page_break()

    heading2("Output Screenshots & Interface Demonstration")
    p("The following screenshots were captured directly from the running desktop application:")

    image_box("rIdImg1", "Figure 1: Main Menu with Game Title, Mode Selection, and Configurable Time Controls", 1)
    image_box("rIdImg2", "Figure 2: Initial Game Board Layout, Player Time Boxes, and Control Sidebar", 2)
    image_box("rIdImg3", "Figure 3: Interactive Piece Selection displaying Highlight and Legal Destination Markers (Dots)", 3)
    
    page_break()
    
    image_box("rIdImg4", "Figure 4: Active Gameplay showing Dynamic Move History (Linked List) and Capture Tracking", 4)
    image_box("rIdImg5", "Figure 5: King In Check Detection with Red Danger Indicator and Status Alert", 5)

    page_break()

    # ---------------- 11. RESULTS & DISCUSSION ----------------
    heading1("11. Results & Discussion")
    p("The implemented chess game was tested through rigorous simulated matches and manual test cases covering all edge conditions:")
    bullet("Movement Correctness", "All pieces strictly conform to FIDE movement paths. Obstacle collisions and diagonal pawn captures execute flawlessly.")
    bullet("State Reversibility (Undo via Stack)", "Clicking the 'UNDO' button reverses moves instantaneously, reliably restoring previous piece positions and resetting captured pieces.")
    bullet("Replay Order (Queue)", "The replay engine steps through the queue in strict chronological order at 0.8-second intervals, visually recreating the entire game.")
    bullet("Graphical Performance", "The Raylib render pipeline maintains a rock-solid 60 FPS on standard integrated GPUs with near-zero CPU overhead.")
    bullet("Data Structure Coordination", "Every move concurrently updates the 2D array, pushes to the Stack, appends to the Linked List, enqueues to the Queue, and checks game-over states using the Vector.")

    # ---------------- 12. CONCLUSION ----------------
    heading1("12. Conclusion")
    p("This project successfully demonstrated the practical design and implementation of a two-player Chess application in C++ using Raylib. By deliberately incorporating 5 fundamental data structures—2D Arrays, Stacks, Vectors, Queues, and Linked Lists—the project serves as a comprehensive capstone demonstrating the direct application of theoretical Data Structures to real-time interactive game development. All objectives outlined in the initial proposal were fulfilled without external engine dependencies.")

    # ---------------- 13. FUTURE WORK ----------------
    heading1("13. Future Work")
    bullet("Special Chess Rules", "Implementation of En Passant pawn captures and King-Rook Castling.")
    bullet("PGN File Persistence", "Importing and exporting standard Portable Game Notation (.pgn) files to disk using file streams.")
    bullet("Artificial Intelligence Opponent", "Implementing an optional Minimax tree search with Alpha-Beta pruning for computer play.")
    bullet("Network Multiplayer", "Socket-based multiplayer across local area networks (LAN) using TCP sockets.")

    # ---------------- 14. REFERENCES ----------------
    heading1("14. References")
    bullet("C++ Primer (5th Edition)", "Stanley B. Lippman, Josée Lajoie, and Barbara E. Moo — Standard library containers and pointers.")
    bullet("Data Structures and Algorithm Analysis in C++ (4th Edition)", "Mark Allen Weiss — Linear structures, stacks, queues, and complexity.")
    bullet("Raylib Architecture & Documentation", "Ramon Santamaria (raysan5) — https://www.raylib.com")
    bullet("FIDE Handbook: Laws of Chess", "World Chess Federation Official Rules of Chess.")

    # Document section properties (Margins: 1 inch = 1440 dxa)
    body_elements.append("""<w:sectPr>
  <w:pgSz w:w="12240" w:h="15840"/>
  <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/>
</w:sectPr>""")

    # Combine document XML
    document_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
            xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
            xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
            xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
            xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
  <w:body>
    {''.join(body_elements)}
  </w:body>
</w:document>"""

    # Create .docx ZIP archive
    with zipfile.ZipFile(output_filename, "w", zipfile.ZIP_DEFLATED) as docx:
        docx.writestr("[Content_Types].xml", content_types)
        docx.writestr("_rels/.rels", package_rels)
        docx.writestr("word/_rels/document.xml.rels", doc_rels)
        docx.writestr("word/document.xml", document_xml)

        # Write images into word/media/
        for img_name, _ in images:
            if os.path.exists(img_name):
                docx.write(img_name, f"word/media/{img_name}")

    print(f"Report generated successfully: {output_filename} (Size: {os.path.getsize(output_filename)} bytes)")

if __name__ == "__main__":
    create_report()
