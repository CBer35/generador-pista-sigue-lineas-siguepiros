package com.sigepiros.generator

import android.Manifest
import android.app.Activity
import android.content.ContentValues
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.provider.MediaStore
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.RadioButton
import android.widget.RadioGroup
import android.widget.ScrollView
import android.widget.Spinner
import android.widget.TextView
import android.widget.Toast
import java.io.File
import java.io.FileOutputStream
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.concurrent.thread
import kotlin.random.Random

class MainActivity : Activity() {

    private lateinit var difficultySpinner: Spinner
    private lateinit var roundGroup: RadioGroup
    private lateinit var roundButtons: List<RadioButton>
    private lateinit var generateButton: Button
    private lateinit var saveButton: Button
    private lateinit var imageView: ImageView
    private lateinit var reportView: TextView
    private lateinit var statusView: TextView

    private var currentBitmap: Bitmap? = null
    private var generating = false
    private var pendingSave = false

    private val blue = Color.parseColor("#003DA5")
    private val yellow = Color.parseColor("#FFCC00")
    private val red = Color.parseColor("#CF142B")
    private val dark = Color.parseColor("#1A2235")
    private val soft = Color.parseColor("#F2F4F8")

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = blue
        buildUi()
    }

    // ---------------------------------------------------------------------
    // Interfaz
    // ---------------------------------------------------------------------

    private fun buildUi() {
        val scroll = ScrollView(this)
        scroll.setBackgroundColor(Color.WHITE)

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(18), dp(20), dp(18), dp(28))
        }
        scroll.addView(root)

        val title = TextView(this).apply {
            text = "SIGEPIROS"
            textSize = 30f
            setTextColor(blue)
            gravity = Gravity.CENTER
            setTypeface(typeface, android.graphics.Typeface.BOLD)
        }
        root.addView(title)

        val subtitle = TextView(this).apply {
            text = "Generador de Pistas · Robot Seguidor de Líneas"
            textSize = 14f
            setTextColor(Color.parseColor("#5A6272"))
            gravity = Gravity.CENTER
        }
        root.addView(subtitle)

        val brand = TextView(this).apply {
            text = "MINCYT · Olimpiadas de Robótica Creativa · Venezuela"
            textSize = 11f
            setTextColor(red)
            gravity = Gravity.CENTER
            setPadding(0, dp(4), 0, dp(16))
        }
        root.addView(brand)

        root.addView(sectionLabel("Dificultad"))
        difficultySpinner = Spinner(this).apply {
            adapter = ArrayAdapter(
                this@MainActivity,
                android.R.layout.simple_spinner_item,
                listOf("Aventura (1)", "Desafío (2)", "Innovación (3)")
            ).also { it.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item) }
            background = rounded(Color.WHITE, 12, soft)
        }
        root.addView(difficultySpinner, matchWidth())

        root.addView(sectionLabel("Ronda"))
        roundGroup = RadioGroup(this).apply { orientation = RadioGroup.HORIZONTAL }
        val r1 = radio("Ronda 1", true)
        val r2 = radio("Ronda 2", false)
        val r3 = radio("Ronda Final", false)
        roundButtons = listOf(r1, r2, r3)
        roundGroup.addView(r1)
        roundGroup.addView(r2)
        roundGroup.addView(r3)
        root.addView(roundGroup, matchWidth())

        generateButton = Button(this).apply {
            text = "Generar Pista"
            setTextColor(Color.BLACK)
            textSize = 16f
            setTypeface(typeface, android.graphics.Typeface.BOLD)
            background = rounded(yellow, 14, yellow)
            setOnClickListener { onGenerate() }
        }
        root.addView(generateButton, matchWidthWithTop(dp(14)))

        statusView = TextView(this).apply {
            text = "Elige dificultad y ronda, luego pulsa Generar Pista."
            textSize = 12f
            setTextColor(Color.parseColor("#5A6272"))
            gravity = Gravity.CENTER
            setPadding(0, dp(8), 0, dp(8))
        }
        root.addView(statusView)

        imageView = ImageView(this).apply {
            adjustViewBounds = true
            scaleType = ImageView.ScaleType.FIT_CENTER
            setBackgroundColor(soft)
            setPadding(dp(8), dp(8), dp(8), dp(8))
            minimumHeight = dp(220)
        }
        root.addView(imageView, matchWidth())

        saveButton = Button(this).apply {
            text = "Guardar PNG en el teléfono"
            setTextColor(Color.WHITE)
            textSize = 15f
            isEnabled = false
            background = rounded(blue, 14, blue)
            setOnClickListener { onSave() }
        }
        root.addView(saveButton, matchWidthWithTop(dp(12)))

        root.addView(sectionLabel("Reporte").apply { setPadding(0, dp(18), 0, dp(6)) })
        reportView = TextView(this).apply {
            text = ""
            textSize = 12.5f
            setTextColor(dark)
            typeface = android.graphics.Typeface.MONOSPACE
            setPadding(dp(12), dp(12), dp(12), dp(12))
            background = rounded(soft, 12, Color.parseColor("#DDE3EC"))
        }
        root.addView(reportView, matchWidth())

        setContentView(scroll)
    }

    private fun sectionLabel(text: String) = TextView(this).apply {
        this.text = text
        textSize = 13f
        setTextColor(blue)
        setTypeface(typeface, android.graphics.Typeface.BOLD)
        setPadding(0, dp(10), 0, dp(6))
    }

    private fun radio(text: String, checked: Boolean) = RadioButton(this).apply {
        this.text = text
        textSize = 13f
        setTextColor(dark)
        isChecked = checked
        buttonTintList = android.content.res.ColorStateList.valueOf(blue)
        layoutParams = LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f)
    }

    private fun matchWidth(): LinearLayout.LayoutParams =
        LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)

    private fun matchWidthWithTop(top: Int): LinearLayout.LayoutParams =
        LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            .also { it.topMargin = top }

    private fun rounded(fill: Int, radiusDp: Int, stroke: Int): GradientDrawable =
        GradientDrawable().apply {
            shape = GradientDrawable.RECTANGLE
            setColor(fill)
            cornerRadius = dp(radiusDp).toFloat()
            setStroke(dp(1), stroke)
        }

    private fun dp(value: Int): Int =
        (value * resources.displayMetrics.density).toInt()

    // ---------------------------------------------------------------------
    // Generación
    // ---------------------------------------------------------------------

    private fun onGenerate() {
        if (generating) return
        generating = true
        generateButton.isEnabled = false
        saveButton.isEnabled = false
        statusView.text = "Generando pista…"
        reportView.text = ""

        val difficulty = difficultySpinner.selectedItemPosition + 1
        val round = roundButtons.indexOfFirst { it.isChecked }.let { if (it < 0) 0 else it } + 1
        val (rows, cols) = dimensions(difficulty, round)

        thread(name = "track-generator") {
            val result = try {
                TrackGenerator.generate(difficulty, rows, cols, Random(System.nanoTime()))
            } catch (e: Exception) {
                null
            }

            runOnUiThread {
                generating = false
                generateButton.isEnabled = true
                if (result == null) {
                    statusView.text = "No se pudo generar la pista. Intenta de nuevo."
                    return@runOnUiThread
                }
                currentBitmap = result.bitmap
                imageView.setImageBitmap(result.bitmap)
                reportView.text = buildReport(difficulty, round, rows, cols, result)
                saveButton.isEnabled = true
                statusView.text = "Pista generada. Puedes guardarla como PNG."
            }
        }
    }

    private fun dimensions(difficulty: Int, round: Int): Pair<Int, Int> {
        val rnd = Random(System.nanoTime())
        return when (round) {
            1 -> when (difficulty) {
                1 -> 3 to 3
                2 -> if (rnd.nextBoolean()) 5 to 3 else 3 to 5
                else -> if (rnd.nextBoolean()) 5 to 4 else 4 to 5
            }
            2 -> when (difficulty) {
                1 -> 4 to 4
                2 -> if (rnd.nextBoolean()) 5 to 4 else 4 to 5
                else -> 5 to 5
            }
            else -> when (difficulty) {
                1 -> 5 to 5
                2 -> 5 to 5
                else -> 6 to 6
            }
        }
    }

    private fun buildReport(
        difficulty: Int,
        round: Int,
        rows: Int,
        cols: Int,
        result: TrackGenerator.TrackResult
    ): String {
        val names = mapOf(1 to "Aventura", 2 to "Desafío", 3 to "Innovación")
        val roundName = when (round) {
            1 -> "Ronda 1"
            2 -> "Ronda 2"
            else -> "Ronda Final"
        }

        val sb = StringBuilder()
        sb.append("Pista ${names[difficulty]} - $roundName - [$rows x $cols]\n")
        sb.append("Reporte de fichas:\n")

        var f1 = 0
        var f2 = 0
        var f3 = 0
        var total = 0

        for ((key, value) in result.counts.toSortedMap()) {
            val tag = when {
                key == 0 -> "C1.00"
                key < 7 -> "C1.0$key"
                key < 10 -> "C2.0$key"
                key < 12 -> "C2.$key"
                else -> "C3.$key"
            }
            sb.append("  - $tag  ->  $value\n")

            when {
                key == 0 -> Unit
                key < 7 -> { f1 += value; total += value }
                key < 12 -> { f2 += value; total += value }
                else -> { f3 += value; total += value }
            }
        }

        sb.append("  > $total fichas, ${rows * 35}cm x ${cols * 35}cm\n")

        val first = f1 * 5 + f2 * 10 + f3 * 15
        if (round == 1) {
            sb.append("\nPuntaje máximo Ronda 1: ${first * 2}\n")
            sb.append("  · Intento 1: $first\n")
            sb.append("  · Intento 2: $first\n")
        } else {
            val second = f1 * 10 + f2 * 20 + f3 * 30
            sb.append("\nPuntaje máximo $roundName: ${first + second}\n")
            sb.append("  · Intento 1: $first\n")
            sb.append("  · Intento 2: $second\n")
        }

        val now = SimpleDateFormat("dd/MM/yyyy | HH:mm:ss", Locale.getDefault()).format(Date())
        sb.append("\nGeneración: $now | F${result.start.r + 1} - C${result.start.c + 1}\n")
        return sb.toString()
    }

    // ---------------------------------------------------------------------
    // Guardado
    // ---------------------------------------------------------------------

    private fun onSave() {
        val bitmap = currentBitmap ?: return
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q &&
            checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) != PackageManager.PERMISSION_GRANTED
        ) {
            pendingSave = true
            requestPermissions(
                arrayOf(Manifest.permission.WRITE_EXTERNAL_STORAGE),
                REQ_WRITE
            )
            return
        }
        saveBitmap(bitmap)
    }

    private fun saveBitmap(bitmap: Bitmap) {
        val name = "SIGEPIROS_${SimpleDateFormat("yyyyMMdd_HHmmss", Locale.US).format(Date())}.png"
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                val values = ContentValues().apply {
                    put(MediaStore.Images.Media.DISPLAY_NAME, name)
                    put(MediaStore.Images.Media.MIME_TYPE, "image/png")
                    put(MediaStore.Images.Media.RELATIVE_PATH, Environment.DIRECTORY_PICTURES + "/SIGEPIROS")
                    put(MediaStore.Images.Media.IS_PENDING, 1)
                }
                val resolver = contentResolver
                val uri = resolver.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, values)
                if (uri == null) {
                    Toast.makeText(this, "No se pudo crear la imagen", Toast.LENGTH_LONG).show()
                    return
                }
                resolver.openOutputStream(uri)?.use { out ->
                    bitmap.compress(Bitmap.CompressFormat.PNG, 100, out)
                }
                values.clear()
                values.put(MediaStore.Images.Media.IS_PENDING, 0)
                resolver.update(uri, values, null, null)
            } else {
                val dir = File(
                    Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_PICTURES),
                    "SIGEPIROS"
                )
                if (!dir.exists()) dir.mkdirs()
                val file = File(dir, name)
                FileOutputStream(file).use { out ->
                    bitmap.compress(Bitmap.CompressFormat.PNG, 100, out)
                }
            }
            Toast.makeText(this, "Guardado en Pictures/SIGEPIROS", Toast.LENGTH_LONG).show()
        } catch (e: Exception) {
            Toast.makeText(this, "Error al guardar: ${e.message}", Toast.LENGTH_LONG).show()
        }
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == REQ_WRITE && pendingSave) {
            pendingSave = false
            if (grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                currentBitmap?.let { saveBitmap(it) }
            } else {
                Toast.makeText(this, "Permiso denegado para guardar", Toast.LENGTH_LONG).show()
            }
        }
    }

    companion object {
        private const val REQ_WRITE = 1001
    }
}
