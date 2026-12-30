package com.foodadditiveguide.app.data

import android.content.Context
import com.foodadditiveguide.app.BuildConfig
import android.database.DatabaseUtils
import android.database.sqlite.SQLiteDatabase
import androidx.room.Room
import androidx.sqlite.db.SupportSQLiteDatabase
import java.io.File
import java.security.MessageDigest
import org.json.JSONObject

object Seed {
    private val tables = listOf(
        "source", "additive", "category", "additive_alias", "additive_identifier",
        "additive_category", "additive_relationship", "food_use", "regulatory_rule",
        "evidence_claim", "evidence_reference", "adi_assessment", "attention_tag",
        "content_reference", "search_document", "catalog_meta"
    )

    // Called once, on IO, before exposing a repository to readers.
    fun open(context: Context, name: String = "catalog.db"): CatalogDatabase {
        val asset = "catalog/catalog.db"
        val info = JSONObject(context.assets.open("catalog/manifest.json").bufferedReader().use { it.readText() })
        check(info.getInt("schema_version") == 1)
        val digest = MessageDigest.getInstance("SHA-256")
        context.assets.open(asset).use { input ->
            val buffer = ByteArray(65536)
            var n = input.read(buffer)
            while (n != -1) {
                digest.update(buffer, 0, n)
                n = input.read(buffer)
            }
        }
        check(digest.digest().joinToString("") { "%02x".format(it) } == info.getString("sha256"))
        val room = Room.databaseBuilder(context, CatalogDatabase::class.java, name)
            .createFromAsset(asset).build()
        try {
            val db = room.openHelper.writableDatabase
            val version = info.getString("content_version")
            if (db.scalar("SELECT value FROM catalog_meta WHERE key='content_version'") != version) {
                val temp = File.createTempFile("catalog-", ".db", context.cacheDir)
                try {
                    context.assets.open(asset).use { input -> temp.outputStream().use { input.copyTo(it) } }
                    SQLiteDatabase.openDatabase(temp.path, null, SQLiteDatabase.OPEN_READONLY).use {
                        refresh(db, it, version)
                    }
                } finally {
                    temp.delete()
                }
            }
            validate(db)
            if (info.has("amendment_sha256")) {
                val data = db.scalar("SELECT value FROM catalog_meta WHERE key='tw_changes'")
                val sha = MessageDigest.getInstance("SHA-256").digest(data.toByteArray())
                check(sha.joinToString("") { "%02x".format(it) } == info.getString("amendment_sha256"))
            }
            return room
        } catch (failure: Throwable) {
            room.close()
            throw failure
        }
    }

    private fun SupportSQLiteDatabase.scalar(sql: String) = query(sql).use {
        check(it.moveToFirst())
        it.getString(0)
    }

    fun validate(db: SupportSQLiteDatabase) {
        check(db.scalar("PRAGMA integrity_check") == "ok")
        check(db.query("PRAGMA foreign_key_check").use { !it.moveToFirst() })
        check(db.scalar("SELECT value FROM catalog_meta WHERE key='schema_version'") == "1")
        check(db.scalar("SELECT value FROM catalog_meta WHERE key='search_index_version'") == "1")
        val preview = db.scalar("SELECT EXISTS(SELECT 1 FROM catalog_meta WHERE key='preview' AND value='upload_names')") == "1"
        if (preview) {
            check(BuildConfig.DEBUG)
            check(db.scalar("""SELECT NOT EXISTS(SELECT 1 FROM additive a WHERE NOT EXISTS
                (SELECT 1 FROM catalog_meta m WHERE m.key='use:'||a.stable_id AND length(m.value)>2))
                AND (SELECT count(*) FROM content_reference WHERE field_key='guide')=
                    (SELECT count(*) FROM additive_category)""") == "1")
            for (table in listOf("regulatory_rule", "food_use", "attention_tag", "evidence_claim",
                "adi_assessment", "additive_alias", "additive_identifier", "additive_relationship")) {
                check(db.scalar("SELECT count(*) FROM $table") == "0")
            }
            check(db.scalar("""SELECT NOT EXISTS(SELECT 1 FROM additive WHERE review_status!='needs_review'
                OR kind!='unknown' OR summary_zh IS NOT NULL OR function_explanation_zh IS NOT NULL)
                AND NOT EXISTS(SELECT 1 FROM source WHERE status!='needs_review')""") == "1")
        } else {
            check(db.scalar("SELECT COUNT(*) FROM catalog_meta WHERE key LIKE 'use:%'") == "0")
            if (db.scalar("SELECT EXISTS(SELECT 1 FROM catalog_meta WHERE key='edition')") == "1") {
                check(db.scalar("""SELECT
                    NOT EXISTS(SELECT 1 FROM source WHERE status!='reviewed' OR license_note IS NULL)
                    AND NOT EXISTS(SELECT 1 FROM additive a WHERE NOT EXISTS(
                        SELECT 1 FROM catalog_meta m WHERE m.key='card:'||a.stable_id AND length(m.value)>2))
                    AND (SELECT count(*) FROM food_use)=(SELECT count(*) FROM additive_category)
                    AND NOT EXISTS(SELECT 1 FROM food_use u LEFT JOIN regulatory_rule r
                        ON u.id=r.id AND u.additive_id=r.additive_id
                        WHERE r.id IS NULL OR length(trim(r.raw_text))=0 OR u.locator IS NULL)
                    AND NOT EXISTS(SELECT 1 FROM adi_assessment WHERE status='numeric'
                        AND (high_decimal IS NULL OR unit IS NULL OR chemical_basis IS NULL OR assessment_date IS NULL))
                    """) == "1")
            }
            check(db.scalar("SELECT NOT EXISTS(SELECT 1 FROM additive WHERE review_status!='reviewed')") == "1")
        }
        check(db.scalar("""SELECT
            (SELECT count(*) FROM additive)=(SELECT count(*) FROM search_document)
            AND (SELECT count(*) FROM additive)=(SELECT count(*) FROM additive_fts)
            AND NOT EXISTS(SELECT 1 FROM search_document d LEFT JOIN additive_fts f
                ON d.additive_id=f.rowid WHERE f.rowid IS NULL OR d.index_terms<>f.index_terms)
            AND NOT EXISTS(SELECT 1 FROM evidence_claim c WHERE review_status<>'reviewed'
                OR NOT EXISTS(SELECT 1 FROM evidence_reference r WHERE r.claim_id=c.id))""") == "1")
    }

    // A complete signed-APK snapshot replaces the catalog rows, never the open file or user data.
    internal fun refresh(db: SupportSQLiteDatabase, stage: SQLiteDatabase, expected: String) {
        check(stage.version == 1 && stage.isDatabaseIntegrityOk)
        check(DatabaseUtils.stringForQuery(stage,
            "SELECT value FROM catalog_meta WHERE key='content_version'", null) == expected)
        // Copy in SQLite. Thousands of per-row ContentValues allocations slow down upgrades,
        // especially on older devices. Only the verified APK snapshot is attached.
        db.execSQL("ATTACH DATABASE ? AS incoming", arrayOf(stage.path))
        try {
            db.beginTransaction()
            try {
                db.execSQL("DELETE FROM main.additive_fts")
                tables.asReversed().forEach { db.execSQL("DELETE FROM main.$it") }
                for (table in tables) {
                    db.execSQL("INSERT INTO main.$table SELECT * FROM incoming.$table ORDER BY rowid")
                }
                db.execSQL("INSERT INTO main.additive_fts(rowid,index_terms) SELECT additive_id,index_terms FROM main.search_document")
                validate(db)
                db.setTransactionSuccessful()
            } finally {
                db.endTransaction()
            }
        } finally {
            db.execSQL("DETACH DATABASE incoming")
        }
    }
}
