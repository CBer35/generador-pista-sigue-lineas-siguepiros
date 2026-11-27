package com.sigepiros.generator

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Path
import android.graphics.PointF
import kotlin.random.Random

/**
 * Motor nativo de generación de pistas SIGEPIROS.
 *
 * Genera un recorrido cerrado sobre una cuadrícula. En dificultad 2 y 3 añade
 * "cuerdas" (caminos alternativos) que crean intersecciones de 3 o 4 caminos,
 * y marca algunas piezas como discontinuas. El dibujo se hace vectorialmente
 * (líneas negras sobre fondo blanco), por lo que no requiere imágenes externas.
 */
object TrackGenerator {

    enum class Dir(val dr: Int, val dc: Int) { N(-1, 0), E(0, 1), S(1, 0), W(0, -1) }

    data class Cell(val r: Int, val c: Int)

    data class TrackResult(
        val bitmap: Bitmap,
        val rows: Int,
        val cols: Int,
        val counts: Map<Int, Int>,
        val start: Cell
    )

    private class Attempt(
        val connections: MutableMap<Cell, MutableSet<Dir>>,
        val start: Cell
    ) {
        fun isCurve(cell: Cell): Boolean {
            val d = connections[cell] ?: return false
            if (d.size != 2) return false
            val ns = Dir.N in d && Dir.S in d
            val ew = Dir.E in d && Dir.W in d
            return !ns && !ew
        }

        fun isStraight(cell: Cell): Boolean {
            val d = connections[cell] ?: return false
            if (d.size != 2) return false
            return (Dir.N in d && Dir.S in d) || (Dir.E in d && Dir.W in d)
        }

        fun curves() = connections.keys.count { isCurve(it) }
        fun intersections() = connections.keys.count { (connections[it]?.size ?: 0) >= 3 }
    }

    private val ALL = Dir.values()

    fun generate(difficulty: Int, rows: Int, cols: Int, rng: Random): TrackResult {
        var best: Attempt? = null
        var bestScore = -1
        var bestValid = false

        repeat(600) {
            val attempt = tryGenerate(difficulty, rows, cols, rng) ?: return@repeat
            val score = quality(attempt, difficulty)
            if (score > bestScore) {
                bestScore = score
                best = attempt
                bestValid = score >= 1000
            }
            if (score >= 1000) {
                return build(attempt, difficulty, rows, cols, rng)
            }
        }

        val attempt = best ?: fallback(rows, cols, rng)
        return build(attempt, difficulty, rows, cols, rng)
    }

    // ---------------------------------------------------------------------
    // Generación
    // ---------------------------------------------------------------------

    private fun tryGenerate(difficulty: Int, rows: Int, cols: Int, rng: Random): Attempt? {
        val n = rows * cols
        val minTarget: Int
        val maxTarget: Int
        if (difficulty == 1) {
            minTarget = maxOf(6, n / 2)
            maxTarget = if (n % 2 == 0) n else n - 1
        } else {
            minTarget = maxOf(8, (n * 0.40).toInt())
            maxTarget = maxOf(minTarget + 2, (n * 0.62).toInt())
        }

        val cycle = findCycle(rows, cols, minTarget, maxTarget, rng) ?: return null
        val connections = mutableMapOf<Cell, MutableSet<Dir>>()
        for (i in cycle.indices) {
            addEdge(connections, cycle[i], cycle[(i + 1) % cycle.size])
        }
        val attempt = Attempt(connections, cycle[0])

        if (difficulty >= 2) {
            val chords = if (difficulty == 2) 1 else rng.nextInt(2, 4) // 2 o 3 cuerdas
            repeat(chords) {
                var ok = false
                var tries = 0
                while (!ok && tries < 80) {
                    tries++
                    ok = addChord(attempt, rows, cols, rng)
                }
            }
        }
        return attempt
    }

    /** Busca un ciclo simple mediante DFS aleatorio con retroceso. */
    private fun findCycle(
        rows: Int,
        cols: Int,
        minLen: Int,
        maxLen: Int,
        rng: Random
    ): List<Cell>? {
        if (maxLen < 4) return null
        val start = Cell(rng.nextInt(rows), rng.nextInt(cols))
        val visited = BooleanArray(rows * cols)
        val path = ArrayList<Cell>()
        var nodes = 0
        val budget = 500_000

        fun dfs(cur: Cell): Boolean {
            if (nodes++ > budget) return false
            path.add(cur)
            visited[cur.r * cols + cur.c] = true
            val len = path.size

            if (len >= minLen && isAdjacent(cur, start)) {
                if (len >= maxLen || rng.nextDouble() < 0.55) return true
            }

            if (len < maxLen) {
                val opts = neighbors(cur, rows, cols)
                    .filter { !visited[it.r * cols + it.c] && it != start }
                    .shuffled(rng)
                for (next in opts) {
                    if (dfs(next)) return true
                    if (nodes > budget) break
                }
            }

            path.removeAt(path.size - 1)
            visited[cur.r * cols + cur.c] = false
            return false
        }

        return if (dfs(start)) path else null
    }

    /** Añade un camino alternativo entre dos celdas del recorrido. */
    private fun addChord(a: Attempt, rows: Int, cols: Int, rng: Random): Boolean {
        val cells = a.connections.keys.toList()
        if (cells.size < 4) return false
        val blocked = a.connections.keys

        repeat(120) {
            val anchorA = cells[rng.nextInt(cells.size)]
            val anchorB = cells[rng.nextInt(cells.size)]
            if (anchorA == anchorB) return@repeat
            if (isAdjacent(anchorA, anchorB)) return@repeat

            val middle = findPathBetween(anchorA, anchorB, blocked, rows, cols, rng)
                ?: return@repeat
            if (middle.isEmpty()) return@repeat

            val full = ArrayList<Cell>(middle.size + 2)
            full.add(anchorA)
            full.addAll(middle)
            full.add(anchorB)
            for (i in 0 until full.size - 1) {
                addEdge(a.connections, full[i], full[i + 1])
            }
            return true
        }
        return false
    }

    private fun findPathBetween(
        from: Cell,
        to: Cell,
        blocked: Set<Cell>,
        rows: Int,
        cols: Int,
        rng: Random
    ): List<Cell>? {
        val visited = HashSet<Cell>()
        val path = ArrayList<Cell>()
        var nodes = 0
        val budget = 200_000
        val maxDepth = maxOf(12, (rows * cols) / 2)

        fun dfs(cur: Cell, depth: Int): Boolean {
            if (nodes++ > budget) return false
            if (depth > maxDepth) return false
            val opts = neighbors(cur, rows, cols)
                .filter { it == to || (it !in blocked && it !in visited) }
                .shuffled(rng)
            for (next in opts) {
                if (next == to) {
                    if (path.isNotEmpty()) return true
                    continue
                }
                if (next in blocked || next in visited) continue
                visited.add(next)
                path.add(next)
                if (dfs(next, depth + 1)) return true
                path.removeAt(path.size - 1)
                visited.remove(next)
            }
            return false
        }

        visited.add(from)
        return if (dfs(from, 0)) ArrayList(path) else null
    }

    private fun fallback(rows: Int, cols: Int, rng: Random): Attempt {
        // Anillo alrededor del borde como último recurso.
        val start = Cell(rng.nextInt(rows), rng.nextInt(cols))
        val connections = mutableMapOf<Cell, MutableSet<Dir>>()
        val top = (0 until cols).map { Cell(0, it) }
        if (rows > 1) {
            val bottom = (0 until cols).map { Cell(rows - 1, it) }
            val left = (1 until rows - 1).map { Cell(it, 0) }
            val right = (1 until rows - 1).map { Cell(it, cols - 1) }
            val ring = ArrayList<Cell>()
            ring.addAll(top)
            if (cols > 1) ring.addAll(right)
            ring.addAll(bottom.reversed().drop(if (cols > 1) 1 else 0))
            if (cols > 1 && rows > 1) ring.addAll(left.reversed())
            for (i in ring.indices) addEdge(connections, ring[i], ring[(i + 1) % ring.size])
        }
        return Attempt(connections, start)
    }

    // ---------------------------------------------------------------------
    // Validación y piezas
    // ---------------------------------------------------------------------

    private fun quality(a: Attempt, difficulty: Int): Int {
        val curves = a.curves()
        val inter = a.intersections()
        val minCurves = when (difficulty) {
            1 -> 4
            2 -> 6
            else -> 8
        }
        if (curves < minCurves) return curves * 10

        val interOk = when (difficulty) {
            1 -> inter == 0
            2 -> inter in 1..4
            else -> inter in 2..6
        }
        if (!interOk) return 500 + inter * 10

        return 1000 + a.connections.size + curves
    }

    private fun chooseDiscontinuities(a: Attempt, difficulty: Int, rng: Random): Set<Cell> {
        if (difficulty == 1) return emptySet()
        val candidates = a.connections.keys
            .filter { a.isStraight(it) || a.isCurve(it) }
            .shuffled(rng)
        val target = if (difficulty == 2) rng.nextInt(2, 5) else 4
        return candidates.take(minOf(target, candidates.size)).toSet()
    }

    private fun pieceId(
        dirs: Set<Dir>,
        difficulty: Int,
        discontinuous: Boolean,
        rng: Random
    ): Int {
        if (dirs.size >= 3) {
            return if (difficulty >= 3) {
                if (dirs.size >= 4) 16 else 13
            } else {
                if (dirs.size >= 4) 11 else 9
            }
        }
        if (dirs.size == 1) return if (difficulty >= 3) 18 else 6
        if (dirs.isEmpty()) return 0

        val straight = (Dir.N in dirs && Dir.S in dirs) || (Dir.E in dirs && Dir.W in dirs)
        return if (straight) {
            when {
                discontinuous -> if (difficulty >= 3) 14 else 10
                else -> 1
            }
        } else {
            when {
                discontinuous -> if (difficulty >= 3) 15 else 10
                difficulty == 1 -> if (rng.nextBoolean()) 2 else 3
                else -> 8
            }
        }
    }

    private fun build(
        attempt: Attempt,
        difficulty: Int,
        rows: Int,
        cols: Int,
        rng: Random
    ): TrackResult {
        val discontinuities = chooseDiscontinuities(attempt, difficulty, rng)
        val counts = mutableMapOf<Int, Int>()

        val empty = rows * cols - attempt.connections.size
        if (empty > 0) counts[0] = empty

        for ((cell, dirs) in attempt.connections) {
            val id = pieceId(dirs, difficulty, cell in discontinuities, rng)
            counts[id] = (counts[id] ?: 0) + 1
        }

        val bitmap = render(attempt.connections, discontinuities, rows, cols)
        return TrackResult(bitmap, rows, cols, counts, attempt.start)
    }

    // ---------------------------------------------------------------------
    // Dibujo vectorial
    // ---------------------------------------------------------------------

    private fun render(
        connections: Map<Cell, Set<Dir>>,
        discontinuities: Set<Cell>,
        rows: Int,
        cols: Int
    ): Bitmap {
        val cellSize = 128
        val bitmap = Bitmap.createBitmap(cols * cellSize, rows * cellSize, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bitmap)
        canvas.drawColor(Color.WHITE)

        val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.rgb(20, 20, 20)
            style = Paint.Style.STROKE
            strokeWidth = cellSize * 0.11f
            strokeCap = Paint.Cap.ROUND
            strokeJoin = Paint.Join.ROUND
        }

        for ((cell, dirs) in connections) {
            if (dirs.isEmpty()) continue
            val cx = cell.c * cellSize + cellSize / 2f
            val cy = cell.r * cellSize + cellSize / 2f
            val isDisc = cell in discontinuities

            if (dirs.size == 2) {
                val straight = (Dir.N in dirs && Dir.S in dirs) ||
                    (Dir.E in dirs && Dir.W in dirs)

                if (!straight) {
                    val d1 = dirs.elementAt(0)
                    val d2 = dirs.elementAt(1)
                    val p1 = edgePoint(cell, d1, cellSize)
                    val p2 = edgePoint(cell, d2, cellSize)
                    val corner = cornerPoint(cell, d1, d2, cellSize)

                    if (!isDisc) {
                        val path = Path()
                        path.moveTo(p1.x, p1.y)
                        path.quadTo(corner.x, corner.y, p2.x, p2.y)
                        canvas.drawPath(path, paint)
                    } else {
                        drawStub(canvas, paint, p1, corner, 0.55f)
                        drawStub(canvas, paint, p2, corner, 0.55f)
                    }
                } else {
                    for (d in dirs) {
                        val p = edgePoint(cell, d, cellSize)
                        if (!isDisc) {
                            canvas.drawLine(cx, cy, p.x, p.y, paint)
                        } else {
                            drawStub(canvas, paint, p, PointF(cx, cy), 0.45f)
                        }
                    }
                }
            } else {
                for (d in dirs) {
                    val p = edgePoint(cell, d, cellSize)
                    if (!isDisc) {
                        canvas.drawLine(cx, cy, p.x, p.y, paint)
                    } else {
                        drawStub(canvas, paint, p, PointF(cx, cy), 0.45f)
                    }
                }
            }
        }

        return bitmap
    }

    private fun drawStub(canvas: Canvas, paint: Paint, from: PointF, toward: PointF, keep: Float) {
        val x = from.x + (toward.x - from.x) * keep
        val y = from.y + (toward.y - from.y) * keep
        canvas.drawLine(from.x, from.y, x, y, paint)
    }

    private fun edgePoint(cell: Cell, dir: Dir, cellSize: Int): PointF {
        val cx = cell.c * cellSize + cellSize / 2f
        val cy = cell.r * cellSize + cellSize / 2f
        return when (dir) {
            Dir.N -> PointF(cx, cell.r * cellSize.toFloat())
            Dir.S -> PointF(cx, (cell.r + 1) * cellSize.toFloat())
            Dir.W -> PointF(cell.c * cellSize.toFloat(), cy)
            Dir.E -> PointF((cell.c + 1) * cellSize.toFloat(), cy)
        }
    }

    private fun cornerPoint(cell: Cell, d1: Dir, d2: Dir, cellSize: Int): PointF {
        val left = cell.c * cellSize.toFloat()
        val right = (cell.c + 1) * cellSize.toFloat()
        val top = cell.r * cellSize.toFloat()
        val bottom = (cell.r + 1) * cellSize.toFloat()

        val east = d1 == Dir.E || d2 == Dir.E
        val south = d1 == Dir.S || d2 == Dir.S
        val x = if (east) right else left
        val y = if (south) bottom else top
        return PointF(x, y)
    }

    // ---------------------------------------------------------------------
    // Utilidades de cuadrícula
    // ---------------------------------------------------------------------

    private fun neighbors(cell: Cell, rows: Int, cols: Int): List<Cell> {
        val result = ArrayList<Cell>(4)
        for (dir in ALL) {
            val nr = cell.r + dir.dr
            val nc = cell.c + dir.dc
            if (nr in 0 until rows && nc in 0 until cols) {
                result.add(Cell(nr, nc))
            }
        }
        return result
    }

    private fun isAdjacent(a: Cell, b: Cell): Boolean {
        val dr = kotlin.math.abs(a.r - b.r)
        val dc = kotlin.math.abs(a.c - b.c)
        return dr + dc == 1
    }

    private fun dirBetween(a: Cell, b: Cell): Dir? {
        for (dir in ALL) {
            if (a.r + dir.dr == b.r && a.c + dir.dc == b.c) return dir
        }
        return null
    }

    private fun Dir.opposite(): Dir = when (this) {
        Dir.N -> Dir.S
        Dir.S -> Dir.N
        Dir.E -> Dir.W
        Dir.W -> Dir.E
    }

    private fun addEdge(
        connections: MutableMap<Cell, MutableSet<Dir>>,
        a: Cell,
        b: Cell
    ) {
        val dir = dirBetween(a, b) ?: return
        connections.getOrPut(a) { mutableSetOf() }.add(dir)
        connections.getOrPut(b) { mutableSetOf() }.add(dir.opposite())
    }
}
