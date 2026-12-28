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
            for (table in listOf("regulatory_rule", "food_use", "attention_tag", "evidence_claim",
                "adi_assessment", "additive_alias", "additive_identifier", "additive_relationship")) {
                check(db.scalar("SELECT count(*) FROM $table") == "0")
            }
            check(db.scalar("""SELECT NOT EXISTS(SELECT 1 FROM additive WHERE review_status!='needs_review'
                OR kind!='unknown' OR summary_zh IS NOT NULL OR function_explanation_zh IS NOT NULL)
                AND NOT EXISTS(SELECT 1 FROM source WHERE status!='needs_review')""") == "1")
        } else {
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
        db.beginTransaction()
        try {
            db.execSQL("DELETE FROM additive_fts")
            tables.asReversed().forEach { db.execSQL("DELETE FROM $it") }
            for (table in tables) {
                stage.rawQuery("SELECT * FROM $table ORDER BY rowid", null).use { cursor ->
                    val values = android.content.ContentValues()
                    while (cursor.moveToNext()) {
                        values.clear()
                        DatabaseUtils.cursorRowToContentValues(cursor, values)
                        db.insert(table, SQLiteDatabase.CONFLICT_ABORT, values)
                    }
                }
            }
            db.execSQL("INSERT INTO additive_fts(rowid,index_terms) SELECT additive_id,index_terms FROM search_document")
            validate(db)
            db.setTransactionSuccessful()
        } finally {
            db.endTransaction()
        }
    }
}
