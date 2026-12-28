package com.foodadditiveguide.app

import android.database.sqlite.SQLiteConstraintException
import androidx.room.Room
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.foodadditiveguide.app.data.*
import com.foodadditiveguide.app.domain.*
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class DeviceDbTest {
    @Test fun nativeFtsAndForeignKeys() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val room = Room.inMemoryDatabaseBuilder(context,CatalogDatabase::class.java).build()
        try {
            val db = room.openHelper.writableDatabase
            val sql = "INSERT INTO additive(id,stable_id,name_zh,normalized_name,kind,review_status,is_active,primary_source_id) VALUES(1,'TEST','甲乙丙丁','甲乙丙丁','unknown','reviewed',1,1)"
            assertThrows(SQLiteConstraintException::class.java) { db.execSQL(sql) }
            db.execSQL("INSERT INTO source(id,authority,jurisdiction,title,url,retrieved_at,language,document_kind,status) VALUES(1,'TEST','TEST','TEST','',1,'TEST','TEST','TEST')")
            db.execSQL(sql)
            val terms=FtsQueryBuilder.terms("甲乙丙丁",true).joinToString(" ")
            db.execSQL("INSERT INTO search_document VALUES(1,'甲乙丙丁','','','',?)",arrayOf(terms))
            db.execSQL("INSERT INTO additive_fts(rowid,index_terms) VALUES(1,?)",arrayOf(terms))
            val repo=CatalogRepository(room.catalog())
            assertNull(repo.getDetail("TEST")!!.additive.nameEn)
            for (s in listOf("乙","乙丙","甲乙丙")) assertEquals(1,repo.search(s,Filters(),0).total)
            assertEquals(0,repo.search("丙乙",Filters(),0).total)
        } finally {
            room.close()
        }
    }
}
