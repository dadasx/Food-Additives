package com.foodadditiveguide.app.data

import androidx.room.*
import java.math.BigDecimal

enum class Review { reviewed, needs_review, rejected }
enum class Legal { permitted_with_conditions, prohibited, not_listed, unknown, not_yet_effective, historical }
enum class Grade { A, B, C, D, U }
enum class Adi { numeric, not_specified, not_allocated, withdrawn, not_applicable, unknown }
enum class Limit { numeric, gmp, quantum_satis, prohibited, not_stated, other }
enum class Substance { additive, group, ingredient, processing_aid, unknown }
enum class Tag { contains_sodium, contains_phosphorus, sensitivity, other }
enum class Scheme { INS, E, CAS, TW, JECFA, OTHER }
enum class Taxonomy { TW, CODEX, APP }
enum class Relation { member_of, related, replaced_by }

// Room's built-in enum converters store enum names, never ordinals.
class DecimalConverters {
    @TypeConverter fun decimal(value: String?): BigDecimal? = value?.toBigDecimal()
    @TypeConverter fun text(value: BigDecimal?): String? = value?.toPlainString()
}

@Entity(
    tableName = "catalog_meta",
    primaryKeys = ["key"]
)
data class CatalogMeta(
    @ColumnInfo(name = "key") val key: String,
    @ColumnInfo(name = "value") val value: String
)

@Entity(
    tableName = "source",
    primaryKeys = ["id"]
)
data class Source(
    @ColumnInfo(name = "id") val id: Long,
    @ColumnInfo(name = "authority") val authority: String,
    @ColumnInfo(name = "jurisdiction") val jurisdiction: String,
    @ColumnInfo(name = "title") val title: String,
    @ColumnInfo(name = "url") val url: String,
    @ColumnInfo(name = "document_version") val documentVersion: String?,
    @ColumnInfo(name = "published_date") val publishedDate: String?,
    @ColumnInfo(name = "retrieved_at") val retrievedAt: Long,
    @ColumnInfo(name = "license_note") val licenseNote: String?,
    @ColumnInfo(name = "sha256") val sha256: String?,
    @ColumnInfo(name = "language") val language: String,
    @ColumnInfo(name = "document_kind") val documentKind: String,
    @ColumnInfo(name = "status") val status: String
)

@Entity(
    tableName = "additive",
    primaryKeys = ["id"],
    foreignKeys = [
        ForeignKey(Source::class, parentColumns = ["id"], childColumns = ["primary_source_id"])
    ],
    indices = [
        Index(value = ["stable_id"], unique = true),
        Index(value = ["normalized_name"]),
        Index(value = ["primary_source_id"])
    ]
)
data class Additive(
    @ColumnInfo(name = "id") val id: Long,
    @ColumnInfo(name = "stable_id") val stableId: String,
    @ColumnInfo(name = "name_zh") val nameZh: String,
    @ColumnInfo(name = "name_en") val nameEn: String?,
    @ColumnInfo(name = "normalized_name") val normalizedName: String,
    @ColumnInfo(name = "kind") val kind: Substance,
    @ColumnInfo(name = "summary_zh") val summaryZh: String?,
    @ColumnInfo(name = "function_explanation_zh") val functionExplanationZh: String?,
    @ColumnInfo(name = "review_status") val reviewStatus: Review,
    @ColumnInfo(name = "is_active") val isActive: Long,
    @ColumnInfo(name = "reviewed_at") val reviewedAt: Long?,
    @ColumnInfo(name = "primary_source_id") val primarySourceId: Long
)

@Entity(
    tableName = "additive_alias",
    primaryKeys = ["id"],
    foreignKeys = [
        ForeignKey(Additive::class, parentColumns = ["id"], childColumns = ["additive_id"]),
        ForeignKey(Source::class, parentColumns = ["id"], childColumns = ["source_id"])
    ],
    indices = [
        Index(value = ["additive_id", "normalized_alias", "kind"], unique = true),
        Index(value = ["normalized_alias"]),
        Index(value = ["source_id"])
    ]
)
data class AdditiveAlias(
    @ColumnInfo(name = "id") val id: Long,
    @ColumnInfo(name = "additive_id") val additiveId: Long,
    @ColumnInfo(name = "alias") val alias: String,
    @ColumnInfo(name = "normalized_alias") val normalizedAlias: String,
    @ColumnInfo(name = "language") val language: String,
    @ColumnInfo(name = "kind") val kind: String,
    @ColumnInfo(name = "source_id") val sourceId: Long
)

@Entity(
    tableName = "additive_identifier",
    primaryKeys = ["id"],
    foreignKeys = [
        ForeignKey(Additive::class, parentColumns = ["id"], childColumns = ["additive_id"]),
        ForeignKey(Source::class, parentColumns = ["id"], childColumns = ["source_id"])
    ],
    indices = [
        Index(value = ["additive_id", "scheme", "normalized_value"], unique = true),
        Index(value = ["scheme", "normalized_value"]),
        Index(value = ["source_id"])
    ]
)
data class AdditiveIdentifier(
    @ColumnInfo(name = "id") val id: Long,
    @ColumnInfo(name = "additive_id") val additiveId: Long,
    @ColumnInfo(name = "scheme") val scheme: Scheme,
    @ColumnInfo(name = "value") val value: String,
    @ColumnInfo(name = "normalized_value") val normalizedValue: String,
    @ColumnInfo(name = "source_id") val sourceId: Long
)

@Entity(
    tableName = "category",
    primaryKeys = ["id"],
    foreignKeys = [
        ForeignKey(Source::class, parentColumns = ["id"], childColumns = ["source_id"])
    ],
    indices = [
        Index(value = ["scheme", "code"], unique = true),
        Index(value = ["source_id"])
    ]
)
data class Category(
    @ColumnInfo(name = "id") val id: Long,
    @ColumnInfo(name = "scheme") val scheme: Taxonomy,
    @ColumnInfo(name = "code") val code: String,
    @ColumnInfo(name = "name_zh") val nameZh: String,
    @ColumnInfo(name = "name_en") val nameEn: String?,
    @ColumnInfo(name = "source_id") val sourceId: Long?
)

@Entity(
    tableName = "additive_category",
    primaryKeys = ["additive_id", "category_id"],
    foreignKeys = [
        ForeignKey(Additive::class, parentColumns = ["id"], childColumns = ["additive_id"]),
        ForeignKey(Category::class, parentColumns = ["id"], childColumns = ["category_id"]),
        ForeignKey(Source::class, parentColumns = ["id"], childColumns = ["source_id"])
    ],
    indices = [
        Index(value = ["category_id"]),
        Index(value = ["source_id"])
    ]
)
data class AdditiveCategory(
    @ColumnInfo(name = "additive_id") val additiveId: Long,
    @ColumnInfo(name = "category_id") val categoryId: Long,
    @ColumnInfo(name = "source_id") val sourceId: Long
)

@Entity(
    tableName = "additive_relationship",
    primaryKeys = ["id"],
    foreignKeys = [
        ForeignKey(Additive::class, parentColumns = ["id"], childColumns = ["from_id"]),
        ForeignKey(Additive::class, parentColumns = ["id"], childColumns = ["to_id"]),
        ForeignKey(Source::class, parentColumns = ["id"], childColumns = ["source_id"])
    ],
    indices = [
        Index(value = ["from_id", "to_id", "relation"], unique = true),
        Index(value = ["to_id"]),
        Index(value = ["source_id"])
    ]
)
data class AdditiveRelationship(
    @ColumnInfo(name = "id") val id: Long,
    @ColumnInfo(name = "from_id") val fromId: Long,
    @ColumnInfo(name = "to_id") val toId: Long,
    @ColumnInfo(name = "relation") val relation: Relation,
    @ColumnInfo(name = "source_id") val sourceId: Long
)

@Entity(
    tableName = "food_use",
    primaryKeys = ["id"],
    foreignKeys = [
        ForeignKey(Additive::class, parentColumns = ["id"], childColumns = ["additive_id"]),
        ForeignKey(Source::class, parentColumns = ["id"], childColumns = ["source_id"])
    ],
    indices = [
        Index(value = ["additive_id"]),
        Index(value = ["source_id"])
    ]
)
data class FoodUse(
    @ColumnInfo(name = "id") val id: Long,
    @ColumnInfo(name = "additive_id") val additiveId: Long,
    @ColumnInfo(name = "food_example_zh") val foodExampleZh: String,
    @ColumnInfo(name = "explanation_zh") val explanationZh: String?,
    @ColumnInfo(name = "source_id") val sourceId: Long,
    @ColumnInfo(name = "locator") val locator: String?
)

@Entity(
    tableName = "regulatory_rule",
    primaryKeys = ["id"],
    foreignKeys = [
        ForeignKey(Additive::class, parentColumns = ["id"], childColumns = ["additive_id"]),
        ForeignKey(Source::class, parentColumns = ["id"], childColumns = ["source_id"])
    ],
    indices = [
        Index(value = ["source_id", "source_record_key"], unique = true),
        Index(value = ["additive_id", "jurisdiction", "effective_from"])
    ]
)
data class RegulatoryRule(
    @ColumnInfo(name = "id") val id: Long,
    @ColumnInfo(name = "additive_id") val additiveId: Long,
    @ColumnInfo(name = "jurisdiction") val jurisdiction: String,
    @ColumnInfo(name = "status") val status: Legal,
    @ColumnInfo(name = "food_category_code") val foodCategoryCode: String?,
    @ColumnInfo(name = "food_category_text") val foodCategoryText: String,
    @ColumnInfo(name = "limit_type") val limitType: Limit,
    @ColumnInfo(name = "max_value_decimal") val maxValueDecimal: BigDecimal?,
    @ColumnInfo(name = "unit") val unit: String?,
    @ColumnInfo(name = "basis") val basis: String?,
    @ColumnInfo(name = "qualifier") val qualifier: String?,
    @ColumnInfo(name = "raw_text") val rawText: String,
    @ColumnInfo(name = "restrictions") val restrictions: String?,
    @ColumnInfo(name = "effective_from") val effectiveFrom: String?,
    @ColumnInfo(name = "effective_to") val effectiveTo: String?,
    @ColumnInfo(name = "published_date") val publishedDate: String?,
    @ColumnInfo(name = "source_id") val sourceId: Long,
    @ColumnInfo(name = "source_record_key") val sourceRecordKey: String,
    @ColumnInfo(name = "locator") val locator: String,
    @ColumnInfo(name = "reviewed_at") val reviewedAt: Long
)

@Entity(
    tableName = "evidence_claim",
    primaryKeys = ["id"],
    foreignKeys = [
        ForeignKey(Additive::class, parentColumns = ["id"], childColumns = ["additive_id"]),
        ForeignKey(EvidenceClaim::class, parentColumns = ["id"], childColumns = ["supersedes_id"])
    ],
    indices = [
        Index(value = ["additive_id", "review_status"]),
        Index(value = ["supersedes_id"])
    ]
)
data class EvidenceClaim(
    @ColumnInfo(name = "id") val id: Long,
    @ColumnInfo(name = "additive_id") val additiveId: Long,
    @ColumnInfo(name = "topic") val topic: String,
    @ColumnInfo(name = "claim_zh") val claimZh: String,
    @ColumnInfo(name = "evidence_grade") val evidenceGrade: Grade,
    @ColumnInfo(name = "reason_zh") val reasonZh: String,
    @ColumnInfo(name = "study_type") val studyType: String,
    @ColumnInfo(name = "population") val population: String?,
    @ColumnInfo(name = "exposure") val exposure: String?,
    @ColumnInfo(name = "outcome") val outcome: String?,
    @ColumnInfo(name = "direction") val direction: String?,
    @ColumnInfo(name = "limitations") val limitations: String,
    @ColumnInfo(name = "reviewer") val reviewer: String,
    @ColumnInfo(name = "reviewed_at") val reviewedAt: Long,
    @ColumnInfo(name = "review_status") val reviewStatus: Review,
    @ColumnInfo(name = "supersedes_id") val supersedesId: Long?
)

@Entity(
    tableName = "evidence_reference",
    primaryKeys = ["claim_id", "source_id", "locator"],
    foreignKeys = [
        ForeignKey(EvidenceClaim::class, parentColumns = ["id"], childColumns = ["claim_id"]),
        ForeignKey(Source::class, parentColumns = ["id"], childColumns = ["source_id"])
    ],
    indices = [
        Index(value = ["source_id"])
    ]
)
data class EvidenceReference(
    @ColumnInfo(name = "claim_id") val claimId: Long,
    @ColumnInfo(name = "source_id") val sourceId: Long,
    @ColumnInfo(name = "locator") val locator: String,
    @ColumnInfo(name = "relevance") val relevance: String
)

@Entity(
    tableName = "adi_assessment",
    primaryKeys = ["id"],
    foreignKeys = [
        ForeignKey(Additive::class, parentColumns = ["id"], childColumns = ["additive_id"]),
        ForeignKey(Additive::class, parentColumns = ["id"], childColumns = ["group_additive_id"]),
        ForeignKey(Source::class, parentColumns = ["id"], childColumns = ["source_id"]),
        ForeignKey(AdiAssessment::class, parentColumns = ["id"], childColumns = ["supersedes_id"])
    ],
    indices = [
        Index(value = ["additive_id", "authority", "assessment_date"]),
        Index(value = ["group_additive_id"]),
        Index(value = ["source_id"]),
        Index(value = ["supersedes_id"])
    ]
)
data class AdiAssessment(
    @ColumnInfo(name = "id") val id: Long,
    @ColumnInfo(name = "additive_id") val additiveId: Long,
    @ColumnInfo(name = "authority") val authority: String,
    @ColumnInfo(name = "status") val status: Adi,
    @ColumnInfo(name = "low_decimal") val lowDecimal: BigDecimal?,
    @ColumnInfo(name = "high_decimal") val highDecimal: BigDecimal?,
    @ColumnInfo(name = "unit") val unit: String?,
    @ColumnInfo(name = "chemical_basis") val chemicalBasis: String?,
    @ColumnInfo(name = "group_additive_id") val groupAdditiveId: Long?,
    @ColumnInfo(name = "population") val population: String?,
    @ColumnInfo(name = "assessment_date") val assessmentDate: String?,
    @ColumnInfo(name = "raw_text") val rawText: String,
    @ColumnInfo(name = "interpretation_zh") val interpretationZh: String,
    @ColumnInfo(name = "source_id") val sourceId: Long,
    @ColumnInfo(name = "locator") val locator: String,
    @ColumnInfo(name = "supersedes_id") val supersedesId: Long?
)

@Entity(
    tableName = "attention_tag",
    primaryKeys = ["id"],
    foreignKeys = [
        ForeignKey(Additive::class, parentColumns = ["id"], childColumns = ["additive_id"]),
        ForeignKey(Source::class, parentColumns = ["id"], childColumns = ["source_id"])
    ],
    indices = [
        Index(value = ["tag", "additive_id"]),
        Index(value = ["additive_id"]),
        Index(value = ["source_id"])
    ]
)
data class AttentionTag(
    @ColumnInfo(name = "id") val id: Long,
    @ColumnInfo(name = "additive_id") val additiveId: Long,
    @ColumnInfo(name = "tag") val tag: Tag,
    @ColumnInfo(name = "note_zh") val noteZh: String,
    @ColumnInfo(name = "source_id") val sourceId: Long,
    @ColumnInfo(name = "locator") val locator: String,
    @ColumnInfo(name = "review_status") val reviewStatus: Review
)

@Entity(
    tableName = "content_reference",
    primaryKeys = ["id"],
    foreignKeys = [
        ForeignKey(Additive::class, parentColumns = ["id"], childColumns = ["additive_id"]),
        ForeignKey(Source::class, parentColumns = ["id"], childColumns = ["source_id"])
    ],
    indices = [
        Index(value = ["additive_id", "field_key", "source_id", "locator"], unique = true),
        Index(value = ["source_id"])
    ]
)
data class ContentReference(
    @ColumnInfo(name = "id") val id: Long,
    @ColumnInfo(name = "additive_id") val additiveId: Long,
    @ColumnInfo(name = "field_key") val fieldKey: String,
    @ColumnInfo(name = "source_id") val sourceId: Long,
    @ColumnInfo(name = "locator") val locator: String
)

@Entity(
    tableName = "search_document",
    primaryKeys = ["additive_id"],
    foreignKeys = [
        ForeignKey(Additive::class, parentColumns = ["id"], childColumns = ["additive_id"])
    ]
)
data class SearchDocument(
    @ColumnInfo(name = "additive_id") val additiveId: Long,
    @ColumnInfo(name = "name_norm") val nameNorm: String,
    @ColumnInfo(name = "aliases_norm") val aliasesNorm: String,
    @ColumnInfo(name = "identifiers_norm") val identifiersNorm: String,
    @ColumnInfo(name = "body_norm") val bodyNorm: String,
    @ColumnInfo(name = "index_terms") val indexTerms: String
)

@Fts4(tokenizer = FtsOptions.TOKENIZER_UNICODE61)
@Entity(tableName = "additive_fts")
data class AdditiveFts(
    @PrimaryKey @ColumnInfo(name = "rowid") val rowId: Long,
    @ColumnInfo(name = "index_terms") val indexTerms: String
)
