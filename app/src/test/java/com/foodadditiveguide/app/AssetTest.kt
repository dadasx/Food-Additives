package com.foodadditiveguide.app

import android.content.Context
import android.database.sqlite.SQLiteDatabase
import androidx.test.core.app.ApplicationProvider
import com.foodadditiveguide.app.data.Seed
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.SQLiteMode

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35])
@SQLiteMode(SQLiteMode.Mode.NATIVE)
class AssetTest {
    @Test fun copyValidateRefreshAndRollback() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        val name = "asset-test.db"
        val room = Seed.open(context, name)
        val stage = context.getDatabasePath("stage.db")
        try {
            val db = room.openHelper.writableDatabase
            fun version() = db.query("SELECT value FROM catalog_meta WHERE key='content_version'").use {
                assertTrue(it.moveToFirst())
                it.getString(0)
            }
            val original = version()
            db.execSQL("UPDATE catalog_meta SET value='older' WHERE key='content_version'")
            context.assets.open("catalog/catalog.db").use { input -> stage.outputStream().use { input.copyTo(it) } }
            SQLiteDatabase.openDatabase(stage.path, null, SQLiteDatabase.OPEN_READWRITE).use { other ->
                other.execSQL("UPDATE catalog_meta SET value='bad' WHERE key='schema_version'")
                assertThrows(IllegalStateException::class.java) { Seed.refresh(db, other, original) }
                assertEquals("older", version())
                other.execSQL("UPDATE catalog_meta SET value='1' WHERE key='schema_version'")
                Seed.refresh(db, other, original)
                assertEquals(original, version())
                Seed.validate(db)
            }
        } finally {
            room.close()
            context.deleteDatabase(name)
            context.deleteDatabase(stage.name)
        }
    }
}
