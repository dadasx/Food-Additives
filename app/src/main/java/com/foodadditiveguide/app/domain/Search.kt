package com.foodadditiveguide.app.domain

import java.text.Normalizer
import java.util.Locale

object SearchNormalizer {
    private val spaces = Regex("[\\s\\p{Z}]+")
    fun normalize(raw: String) = Normalizer.normalize(raw, Normalizer.Form.NFKC)
        .lowercase(Locale.ROOT).trim().replace(spaces, " ")
}

data class Identifier(val scheme: String?, val value: String)

object IdentifierParser {
    private val numbered = Regex("""(e|ins)\s*(\d{1,4}[a-z]?(?:\([ivx]+\))?)""")
    private val cas = Regex("""(?:cas\s*)?(\d{2,7}-\d{2}-\d)""")
    private val local = Regex("""tw\s*([a-z0-9]+(?:-[a-z0-9]+)*)""")
    fun parse(text: String): Identifier? {
        val n = SearchNormalizer.normalize(text)
        numbered.matchEntire(n)?.let { return Identifier(it.groupValues[1].uppercase(Locale.ROOT), it.groupValues[2]) }
        local.matchEntire(n)?.let { return Identifier("TW", it.groupValues[1]) }
        cas.matchEntire(n)?.let {
            val value = it.groupValues[1]
            val digits = value.filter(Char::isDigit)
            val sum = digits.dropLast(1).reversed().mapIndexed { i, c -> (i+1)*c.digitToInt() }.sum()
            if (sum % 10 == digits.last().digitToInt()) return Identifier("CAS", value)
        }
        return if (n.matches(Regex("[0-9]+"))) Identifier(null, n) else null
    }
}

object CjkTokenizer {
    fun tokens(text: String, index: Boolean): Set<String> {
        val out = linkedSetOf<String>()
        var previous: String? = null
        var previousPaired = false
        fun finish() {
            if (previous != null && !previousPaired) out.add("u$previous")
            previous = null
            previousPaired = false
        }
        text.codePoints().forEach { cp ->
            if (Character.UnicodeScript.of(cp) == Character.UnicodeScript.HAN) {
                val code = cp.toString(16)
                if (index) out.add("u$code")
                if (previous != null) {
                    out.add("b$previous$code")
                    previousPaired = true
                }
                previous = code
            } else finish()
        }
        finish()
        return out
    }
}

object FtsQueryBuilder {
    fun terms(text: String, index: Boolean = false): Set<String> =
        CjkTokenizer.tokens(text, index) + Regex("[a-z0-9]+").findAll(text).map { "w"+it.value }
    // Whitespace is implicit AND even on SQLite builds without FTS3_PARENTHESIS.
    fun build(tokens: Set<String>) = tokens.joinToString(" ") {
        require(it.matches(Regex("[ub][0-9a-f]+|w[a-z0-9]+")))
        if (it.startsWith('w')) "$it*" else it
    }
    fun escapeLike(text: String) = text.replace("\\","\\\\").replace("%","\\%").replace("_","\\_")
}

data class Filters(val category: Long? = null, val tag: String? = null)
enum class Problem { TOO_LONG, INVALID }

data class SearchPlan(val text: String, val id: Identifier?, val problem: Problem?) {
    companion object {
        fun from(raw: String): SearchPlan {
            if (raw.codePointCount(0, raw.length) > 128) return SearchPlan("",null,Problem.TOO_LONG)
            val n = SearchNormalizer.normalize(raw)
            val id = IdentifierParser.parse(n)
            val tokens = FtsQueryBuilder.terms(n)
            val problem = when {
                n.isEmpty() -> null
                n.codePointCount(0,n.length)>128 || n.split(' ').size>20 || tokens.size>20 -> Problem.TOO_LONG
                tokens.isEmpty() || n.any { it in "\"*\u0000" } -> Problem.INVALID
                id == null && n.matches(Regex("""(?:cas\s*)?\d+-\d+-\d+""")) -> Problem.INVALID
                else -> null
            }
            return SearchPlan(n,id,problem)
        }
    }
}
