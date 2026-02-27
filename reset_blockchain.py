#!/usr/bin/env python3
"""
Reset Script - Clear ALL blockchain data and user balances
Use this to start testing from scratch
"""

from app import app, db
from models import User, BlockchainTransaction, TransactionRequest, SettlementRequest, Payment, AuditLog

def reset_everything():
    with app.app_context():
        print("🔄 Starting complete system reset...")
        
        try:
            # 1. Delete ALL blockchain transactions
            print("\n📦 Deleting blockchain transactions...")
            deleted_blockchain = BlockchainTransaction.query.delete()
            print(f"   ✓ Deleted {deleted_blockchain} blockchain transactions")
            
            # 2. Delete ALL transaction requests
            print("\n📝 Deleting transaction requests...")
            deleted_requests = TransactionRequest.query.delete()
            print(f"   ✓ Deleted {deleted_requests} transaction requests")
            
            # 3. Delete ALL settlement requests
            print("\n🏦 Deleting settlement requests...")
            try:
                deleted_settlements = SettlementRequest.query.delete()
                print(f"   ✓ Deleted {deleted_settlements} settlement requests")
            except Exception as e:
                print(f"   ⚠️  SettlementRequest table doesn't exist (skipping): {e}")
            
            # 4. Delete ALL payment records
            print("\n💳 Deleting payment records...")
            deleted_payments = Payment.query.delete()
            print(f"   ✓ Deleted {deleted_payments} payment records")
            
            # 5. Reset ALL user coin balances to 0
            print("\n💰 Resetting user balances...")
            all_users = User.query.all()
            for user in all_users:
                user.coins = 0
            print(f"   ✓ Reset {len(all_users)} user balances to 0 MET")
            
            # 6. Commit all changes
            db.session.commit()
            
            print("\n✅ SUCCESS! System completely reset.")
            print("\n📋 Next steps:")
            print("   1. Restart your Flask server")
            print("   2. Login as bank (Chirag Modi)")
            print("   3. Mint coins to reserve")
            print("   4. Start testing the full cycle!")
            print("\n🚀 Fresh start ready!\n")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ ERROR during reset: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    print("⚠️  This will DELETE ALL blockchain data and reset balances!")
    print("🚀 Starting reset NOW...\n")
    reset_everything()

