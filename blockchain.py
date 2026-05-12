import json
import datetime
import uuid
import hashlib
import os

# Global settings
DIFFICULTY_LEVEL = 4  # Number of leading zeros required in block hashes
SHOW_HASHES = True    # Flag to control hash display during mining

blockchain_folder = os.path.join(os.curdir, "blocks")


def get_difficulty_prefix():
    """Generate the target prefix string based on current difficulty level.

    Returns:
        str: String consisting of DIFFICULTY_LEVEL zeros
    """
    return "0" * DIFFICULTY_LEVEL


def create_genesis_block():
    """Create and save the genesis (first) block of the blockchain.

    Returns:
        bool: True if genesis block was created successfully, False otherwise
    """
    genesis_block = {
        "id": "00000000-0000-0000-0000-000000000000",
        "who": "Genesis",
        "to_whom": "System",
        "amount": 0.0,
        "timestamp": str(datetime.datetime.now()),
        "hash_sha256": "0" * 64,
        "previous_hash": "0" * 64,
        "difficulty": DIFFICULTY_LEVEL
    }

    os.makedirs(blockchain_folder, exist_ok=True)
    genesis_block_path = os.path.join(blockchain_folder, "0")

    try:
        with open(genesis_block_path, "w") as file:
            json.dump(genesis_block, file, indent=4)
        print("Genesis block created successfully.")
        return True
    except Exception as e:
        print(f"Failed to create genesis block: {e}")
        return False


def get_transaction_data():
    """Prompt user for transaction details and validate the input.

    Returns:
        tuple: (sender_name, recipient_name, amount) if valid, None if cancelled
    """
    print("\n" + "="*40)
    print("TRANSACTION DATA ENTRY".center(40))
    print("="*40)

    while True:
        try:
            # Sender name validation
            while True:
                who = input("Enter sender name: ").strip()
                if not who:
                    print("❌ Sender name cannot be empty!")
                    continue
                if not all(c.isdigit() or c.isalpha() or c.isspace() for c in who):
                    print("❌ Sender name should contain only letters and spaces")
                    continue
                break

            # Recipient name validation
            while True:
                to_whom = input("Enter recipient's name: ").strip()
                if not to_whom:
                    print("❌ Recipient name cannot be empty!")
                    continue
                if not all(c.isdigit() or c.isalpha() or c.isspace() for c in to_whom):
                    print("❌ Recipient name should contain only letters and spaces")
                    continue
                if to_whom == who:
                    print("❌ Sender and recipient cannot be the same!")
                    continue
                break

            # Amount validation
            while True:
                amount_str = input("Enter amount: ").strip()
                try:
                    amount = float(amount_str)
                    if amount <= 0:
                        print("❌ Amount must be positive!")
                        continue
                    if len(amount_str.split('.')[-1]) > 2:
                        print(
                            "⚠️ Warning: Amount has more than 2 decimal places. Rounding to 2 decimals.")
                        amount = round(amount, 2)
                    break
                except ValueError:
                    print("❌ Please enter a valid number (e.g. 10.50)!")

            # Transaction confirmation
            print("\nTransaction Summary:")
            print(f"From: {who}")
            print(f"To: {to_whom}")
            print(f"Amount: {amount:.2f}")

            confirm = input("Confirm transaction? (y/n): ").lower()
            if confirm == 'y':
                return who, to_whom, round(amount, 2)

            print("Transaction cancelled. Starting over...\n")

        except KeyboardInterrupt:
            print("\nOperation cancelled by user.")
            return None
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return None


def get_blocks_list():
    """Get list of all block numbers in the blockchain.

    Returns:
        list: Sorted list of block numbers as integers
    """
    try:
        files = [f for f in os.listdir(blockchain_folder) if f.isdigit()]
        return sorted([int(f) for f in files], key=lambda x: int(x))
    except FileNotFoundError:
        return []


def calculate_hash(data: dict) -> str:
    """Calculate SHA-256 hash of a dictionary.

    Args:
        data (dict): Data to be hashed

    Returns:
        str: Hexadecimal string representation of the hash
    """
    sorted_data = json.dumps(data, sort_keys=True).encode()
    return hashlib.sha256(sorted_data).hexdigest()


def mine_block_hash(block_data: dict) -> tuple:
    """Mine a block by finding a nonce that produces a valid hash.

    Args:
        block_data (dict): Block data to be mined

    Returns:
        tuple: (valid_hash, nonce) that meets the difficulty requirement
    """
    nonce = 0
    start_time = datetime.datetime.now()
    attempts = 0
    target_prefix = get_difficulty_prefix()

    print(
        f"\nStart mining with difficulty: {target_prefix} ({DIFFICULTY_LEVEL} zeros)")

    while True:
        attempts += 1
        temp_data = block_data.copy()
        temp_data["nonce"] = nonce
        block_hash = calculate_hash(temp_data)

        if SHOW_HASHES and attempts % 1000 == 0:
            print(f"Attempt #{attempts}: {block_hash}")

        if block_hash.startswith(target_prefix):
            print(f"\n✅ Found valid hash after {attempts} attempts")
            print(f"\n✅ Hash {block_hash}")
            print(f"\nTime spent: {datetime.datetime.now() - start_time}")
            return block_hash, nonce
        nonce += 1


def create_block_structure():
    """Create a new block structure with transaction data.

    Returns:
        dict: Complete block data with valid hash and nonce

    Raises:
        Exception: If blockchain is empty (no genesis block)
    """
    blocks = get_blocks_list()
    if not blocks:
        raise Exception("Blockchain is empty! Create genesis block first.")

    last_block = str(blocks[-1])
    prev_block_path = os.path.join(blockchain_folder, last_block)
    prev_data = read_json(prev_block_path)

    who, to_whom, amount = get_transaction_data()

    new_block = {
        "id": str(uuid.uuid4()),
        "previous_hash": prev_data["hash_sha256"],
        "who": who,
        "to_whom": to_whom,
        "amount": amount,
        "timestamp": str(datetime.datetime.now()),
        "difficulty": DIFFICULTY_LEVEL
    }

    final_hash, nonce = mine_block_hash(new_block)
    new_block["hash_sha256"] = final_hash
    new_block["nonce"] = nonce

    return new_block


def save_data_into_json(data: dict):
    """Save block data to a JSON file with proper UTF-8 encoding and ensure_ascii=False.

    Args:
        data (dict): Block data to be saved

    Returns:
        bool: True if save was successful
    """
    blocks = get_blocks_list()
    new_block_number = blocks[-1] + 1 if blocks else 0
    block_path = os.path.join(blockchain_folder, str(new_block_number))

    try:
        with open(block_path, "w", encoding='utf-8') as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
        print(f"\n✅ Block #{new_block_number} created successfully!")
        return True
    except Exception as e:
        print(f"❌ Failed to save block {new_block_number}: {e}")
        return False


def read_json(json_file: str):
    """Read JSON data from a file.

    Args:
        json_file (str): Path to JSON file

    Returns:
        dict: Parsed JSON data
    """
    with open(json_file, "r") as file:
        return json.load(file)


def check_blocks():
    """Validate the integrity of the blockchain including:
    1. Chain structure (previous_hash references)
    2. Block content integrity (recalculated hashes)
    3. Difficulty requirements
    4. Block data consistency

    Returns:
        bool: True if blockchain is fully valid, False if any issues found
    """
    blocks = get_blocks_list()
    if not blocks:
        print("Blockchain is empty!")
        return True

    print("\nStarting comprehensive blockchain validation...")

    # 1. Validate genesis block exists and is correct
    genesis_path = os.path.join(blockchain_folder, "0")
    if not os.path.exists(genesis_path):
        print("❌ Genesis block (0) is missing!")
        return False

    try:
        genesis_data = read_json(genesis_path)
        if genesis_data["hash_sha256"] != "0" * 64:
            print("❌ Genesis block is corrupted!")
            return False
    except Exception as e:
        print(f"❌ Genesis block validation failed: {e}")
        return False

    # 2. Validate each subsequent block
    for i in range(1, len(blocks)):
        current_block_num = blocks[i]
        current_path = os.path.join(blockchain_folder, str(current_block_num))

        # Check block file exists
        if not os.path.exists(current_path):
            print(f"❌ Block {current_block_num} file is missing!")
            return False

        try:
            current_data = read_json(current_path)
        except Exception as e:
            print(f"❌ Failed to read block {current_block_num}: {e}")
            return False

        # 2a. Verify block content integrity by recalculating hash
        required_fields = ['id', 'previous_hash', 'who', 'to_whom',
                           'amount', 'timestamp', 'difficulty', 'nonce']
        if not all(field in current_data for field in required_fields):
            print(f"❌ Block {current_block_num} is missing required fields!")
            return False

        # Create temporary copy without hash for recalculation
        temp_data = {k: v for k, v in current_data.items()
                     if k != "hash_sha256"}
        try:
            recalculated_hash = calculate_hash(temp_data)
        except Exception as e:
            print(
                f"❌ Failed to recalculate hash for block {current_block_num}: {e}")
            return False

        # 2b. Verify hash matches content
        if recalculated_hash != current_data["hash_sha256"]:
            print(
                f"❌ Block {current_block_num} content doesn't match its hash!")
            print(f"  Stored hash:    {current_data['hash_sha256']}")
            print(f"  Recalculated:   {recalculated_hash}")
            print("Possible causes:")
            print("- Block data was modified manually")
            print("- Block file was corrupted")
            return False

        # 2c. Verify hash meets difficulty requirement
        required_difficulty = current_data.get("difficulty", DIFFICULTY_LEVEL)
        if not current_data["hash_sha256"].startswith("0" * required_difficulty):
            print(
                f"❌ Block {current_block_num} doesn't meet its difficulty requirement!")
            print(f"  Required: {required_difficulty} leading zeros")
            print(f"  Actual:   {current_data['hash_sha256']}")
            return False

        # 2d. Verify previous block reference
        prev_block_num = blocks[i-1]
        prev_block_path = os.path.join(blockchain_folder, str(prev_block_num))

        if not os.path.exists(prev_block_path):
            print(f"❌ Previous block {prev_block_num} is missing!")
            return False

        try:
            prev_data = read_json(prev_block_path)
            if current_data["previous_hash"] != prev_data["hash_sha256"]:
                print(
                    f"❌ Block {current_block_num} has incorrect previous block reference!")
                print(
                    f"  Expected: {prev_data['hash_sha256']} (from block {prev_block_num})")
                print(f"  Actual:   {current_data['previous_hash']}")
                return False
        except Exception as e:
            print(f"❌ Failed to verify previous block {prev_block_num}: {e}")
            return False

    print("✅ Blockchain is fully valid - all blocks are properly linked and contents are intact!")
    return True


def main():
    """Main function to run the blockchain application."""
    global DIFFICULTY_LEVEL, SHOW_HASHES

    # Create genesis block if it doesn't exist
    if not os.path.exists(os.path.join(blockchain_folder, "0")):
        if not create_genesis_block():
            print("Critical error: Cannot initialize blockchain without genesis block!")
            return

    while True:
        print(f"\n1. Add new block")
        print(f"2. Validate blockchain")
        print(
            f"3. Change mining difficulty (current: {DIFFICULTY_LEVEL} zeros)")
        print(
            f"4. Toggle hash display (current: {'ON' if SHOW_HASHES else 'OFF'})")
        print(f"5. Exit")
        choice = input("Choose action: ")

        if choice == "1":
            if not get_blocks_list():
                print("Error: Blockchain not initialized. Creating genesis block...")
                if not create_genesis_block():
                    continue
            try:
                new_block = create_block_structure()
                save_data_into_json(new_block)
            except Exception as e:
                print(f"Error: {e}")
        elif choice == "2":
            if not get_blocks_list():
                print("Blockchain is empty! Create genesis block first.")
            else:
                check_blocks()
        elif choice == "3":
            try:
                new_diff = int(
                    input("Enter number of leading zeros (1-6 recommended): "))
                if 1 <= new_diff <= 10:
                    DIFFICULTY_LEVEL = new_diff
                    print(f"Difficulty changed to: {DIFFICULTY_LEVEL} zeros")
                else:
                    print("Please enter value between 1 and 10")
            except ValueError:
                print("Please enter a valid number!")
        elif choice == "4":
            SHOW_HASHES = not SHOW_HASHES
            print(f"Hash display is now {'ON' if SHOW_HASHES else 'OFF'}")
        elif choice == "5":
            break
        else:
            print("\n❌ Invalid choice!\n")


if __name__ == "__main__":
    main()
