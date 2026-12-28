package com.foodadditiveguide.app.data

import androidx.room.*

@Database(
    entities = [
        CatalogMeta::class,
        Source::class,
        Additive::class,
        AdditiveAlias::class,
        AdditiveIdentifier::class,
        Category::class,
        AdditiveCategory::class,
        AdditiveRelationship::class,
        FoodUse::class,
        RegulatoryRule::class,
        EvidenceClaim::class,
        EvidenceReference::class,
        AdiAssessment::class,
        AttentionTag::class,
        ContentReference::class,
        SearchDocument::class,
        AdditiveFts::class
    ],
    version = 1,
    exportSchema = true
)
@TypeConverters(DecimalConverters::class)
abstract class CatalogDatabase : RoomDatabase() {
    abstract fun catalog(): CatalogDao
}
