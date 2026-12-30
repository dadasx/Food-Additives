package com.foodadditiveguide.app.data

import androidx.sqlite.db.SimpleSQLiteQuery
import com.foodadditiveguide.app.domain.*

data class Results(val rows: List<CardRow>, val total: Int, val problem: Problem? = null)

object SearchSql {
    const val PAGE = 40
    fun query(plan: SearchPlan, filters: Filters, page: Int): SimpleSQLiteQuery {
        require(plan.problem == null && page in 0..10000)
        val args = mutableListOf<Any>()
        val where = mutableListOf("a.is_active=1", VISIBLE)
        val n = plan.text
        // Keep each name on its own line. Exact and prefix checks never span aliases.
        val rank = if (n.isEmpty() || plan.id != null) "0" else {
            repeat(6) { args.add(n) }
            """CASE
                WHEN instr(char(10)||d.name_norm||char(10),char(10)||?||char(10))>0 THEN 1
                WHEN instr(char(10)||d.aliases_norm||char(10),char(10)||?||char(10))>0 THEN 2
                WHEN instr(char(10)||d.name_norm,char(10)||?)>0
                  OR instr(char(10)||d.aliases_norm,char(10)||?)>0 THEN 3
                WHEN instr(d.name_norm,?)>0 OR instr(d.aliases_norm,?)>0 THEN 4
                ELSE 5 END"""
        }
        if (plan.id != null) {
            val scheme = plan.id.scheme
            val condition = if (scheme != null) {
                args.add(scheme)
                "i.scheme=?"
            } else "i.scheme IN ('E','INS','JECFA','OTHER')"
            where += "EXISTS(SELECT 1 FROM additive_identifier i WHERE i.additive_id=a.id AND $condition AND i.normalized_value=?)"
            args.add(plan.id.value)
        } else if (n.isNotEmpty()) {
            val all = FtsQueryBuilder.terms(n)
            val han = CjkTokenizer.tokens(n, false)
            val lookup = "a.id IN (SELECT rowid FROM additive_fts WHERE additive_fts MATCH ?)"
            val haystack = "(d.name_norm||char(10)||d.aliases_norm||char(10)||d.body_norm)"
            args.add(FtsQueryBuilder.build(all))
            if (all == han) {
                where += lookup
            } else {
                // English infix fallback, still restricted by any Han terms.
                val guard = if (han.isEmpty()) "" else {
                    args.add(FtsQueryBuilder.build(han))
                    "$lookup AND "
                }
                val word = all.first { it.startsWith('w') }.drop(1)
                where += "($lookup OR ($guard$haystack LIKE ? ESCAPE '\\'))"
                args.add("%"+FtsQueryBuilder.escapeLike(word)+"%")
            }
            for (segment in n.split(' ')) {
                where += "instr($haystack,?)>0"
                args.add(segment)
            }
        }
        filters.category?.let {
            where += "EXISTS(SELECT 1 FROM additive_category ac WHERE ac.additive_id=a.id AND ac.category_id=?)"
            args.add(it)
        }
        filters.tag?.let {
            where += "EXISTS(SELECT 1 FROM attention_tag t WHERE t.additive_id=a.id AND t.tag=? AND t.review_status='reviewed')"
            args.add(it)
        }
        args.add(PAGE)
        args.add(PAGE * page)
        // No window functions: API 26 ships SQLite before 3.25.
        val sql = """WITH hits AS (
            SELECT a.id,a.stable_id,a.name_zh,a.name_en,a.primary_source_id,$rank AS priority
            FROM additive a JOIN search_document d ON d.additive_id=a.id
            WHERE ${where.joinToString(" AND ")}
        ) SELECT h.stable_id AS stableId,h.name_zh AS nameZh,h.name_en AS nameEn,
          (SELECT group_concat(c.name_zh,' · ') FROM category c JOIN additive_category ac
            ON ac.category_id=c.id WHERE ac.additive_id=h.id) AS categories,
          (SELECT group_concat(i.scheme||' '||i.value,' · ') FROM additive_identifier i WHERE i.additive_id=h.id) AS codes,
          (SELECT value FROM catalog_meta WHERE key='card:'||h.stable_id) AS guideJson,
          (SELECT count(*) FROM hits) AS total
          FROM hits h ORDER BY h.priority,h.primary_source_id,h.name_zh,h.id LIMIT ? OFFSET ?"""
        return SimpleSQLiteQuery(sql,args.toTypedArray())
    }
}
