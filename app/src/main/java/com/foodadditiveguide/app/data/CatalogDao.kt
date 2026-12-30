package com.foodadditiveguide.app.data

import androidx.room.*
import androidx.sqlite.db.SupportSQLiteQuery

data class CategoryCount(@Embedded val category: Category, val total: Int)
data class CardRow(
    val stableId: String, val nameZh: String, val nameEn: String?,
    val categories: String?, val codes: String?, val total: Int,
    val guideJson: String? = null
) {
    @Ignore val notes = readNotes(guideJson)
}
data class Detail(
    val additive: Additive, val aliases: List<AdditiveAlias>, val codes: List<AdditiveIdentifier>,
    val categories: List<Category>, val uses: List<FoodUse>, val rules: List<RegulatoryRule>,
    val claims: List<EvidenceClaim>, val citations: List<EvidenceReference>,
    val adi: List<AdiAssessment>, val tags: List<AttentionTag>, val refs: List<ContentReference>,
    val notes: List<UseNote> = emptyList()
)

@Dao
interface CatalogDao {
    @Query("SELECT * FROM catalog_meta WHERE `key` NOT LIKE 'use:%' AND `key` NOT LIKE 'card:%'") suspend fun metadata(): List<CatalogMeta>
    @Query("SELECT value FROM catalog_meta WHERE `key`='card:' || :id") suspend fun guide(id: String): String?
    @Query("SELECT * FROM source WHERE id=:id") suspend fun source(id: Long): Source?
    @Query("SELECT * FROM source ORDER BY id") suspend fun sources(): List<Source>
    @Query("SELECT * FROM additive a WHERE stable_id=:id AND $VISIBLE AND is_active=1")
    suspend fun additive(id: String): Additive?
    @Query("""SELECT c.*, COUNT(*) AS total FROM category c
        JOIN additive_category ac ON ac.category_id=c.id JOIN additive a ON ac.additive_id=a.id
        WHERE c.scheme=:scheme AND a.is_active=1 AND $VISIBLE
        GROUP BY c.id ORDER BY c.code""")
    suspend fun categories(scheme: Taxonomy): List<CategoryCount>
    @Query("SELECT * FROM additive_alias WHERE additive_id=:id") suspend fun aliases(id: Long): List<AdditiveAlias>
    @Query("SELECT * FROM additive_identifier WHERE additive_id=:id") suspend fun codes(id: Long): List<AdditiveIdentifier>
    @Query("SELECT c.* FROM category c JOIN additive_category ac ON c.id=ac.category_id WHERE ac.additive_id=:id")
    suspend fun groups(id: Long): List<Category>
    @Query("SELECT * FROM food_use WHERE additive_id=:id") suspend fun uses(id: Long): List<FoodUse>
    @Query("SELECT * FROM regulatory_rule WHERE additive_id=:id ORDER BY jurisdiction='TW' DESC,jurisdiction,effective_from DESC,id")
    suspend fun rules(id: Long): List<RegulatoryRule>
    @Query("""SELECT * FROM evidence_claim c WHERE additive_id=:id AND review_status='reviewed'
        AND EXISTS(SELECT 1 FROM evidence_reference WHERE claim_id=c.id)
        AND NOT EXISTS(SELECT 1 FROM evidence_claim n WHERE n.supersedes_id=c.id AND n.review_status='reviewed')""")
    suspend fun claims(id: Long): List<EvidenceClaim>
    @Query("SELECT r.* FROM evidence_reference r JOIN evidence_claim c ON r.claim_id=c.id WHERE c.additive_id=:id")
    suspend fun citations(id: Long): List<EvidenceReference>
    @Query("""SELECT * FROM adi_assessment a WHERE additive_id=:id
        AND NOT EXISTS(SELECT 1 FROM adi_assessment n WHERE n.supersedes_id=a.id)""")
    suspend fun assessments(id: Long): List<AdiAssessment>
    @Query("SELECT * FROM attention_tag WHERE additive_id=:id AND review_status='reviewed'")
    suspend fun tags(id: Long): List<AttentionTag>
    @Query("SELECT * FROM content_reference WHERE additive_id=:id") suspend fun refs(id: Long): List<ContentReference>
    @RawQuery suspend fun search(query: SupportSQLiteQuery): List<CardRow>
    @Transaction
    suspend fun detail(stableId: String): Detail? {
        val item = additive(stableId) ?: return null
        val id = item.id
        return Detail(item, aliases(id), codes(id), groups(id), uses(id), rules(id), claims(id),
            citations(id), assessments(id), tags(id), refs(id), readNotes(guide(stableId)))
    }
}

class CatalogRepository(private val dao: CatalogDao) {
    suspend fun search(query: String, filters: com.foodadditiveguide.app.domain.Filters, page: Int): Results {
        val plan = com.foodadditiveguide.app.domain.SearchPlan.from(query)
        if (plan.problem != null) return Results(emptyList(), 0, plan.problem)
        val rows = dao.search(SearchSql.query(plan, filters, page))
        return Results(rows, rows.firstOrNull()?.total ?: 0)
    }
    suspend fun getDetail(stableId: String) = dao.detail(stableId)
    suspend fun getSource(id: Long) = dao.source(id)
    suspend fun getSources() = dao.sources()
    suspend fun getCategories(scheme: Taxonomy) = dao.categories(scheme)
    suspend fun getCatalogMetadata() = dao.metadata().associate { it.key to it.value }
}
