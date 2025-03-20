# o código deste ficheiro foi feito com bastante ajuda do chatgpt
# este ficheiro serve para automatizar o processo de angariação de dados
# corre os programas várias vezes com valores diferentes e vai guardando os resultados num ficheiro data.csv (criado automaticamente dentro da pasta bin)
# este ficheiro data.csv depois será importado para um programa como excel para poder ser trabalhado e analisado

CSV_FILE_NAME_AND_PATH = "bin/data.csv"
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1351688766850601123/4GRX6qtJVc9IS3HmZz3Qcl1R7lA7cna7LNYM8VEX2i9OKxMePn6ddgGsDrc1gDzagh_l"
NUMBER_TESTS_TO_RUN = 3
MAX_RETRIES = 5  # Number of retries
RETRY_DELAY = 5  # Delay in seconds before retrying

import os
import subprocess
import csv
import requests
import time

def run_cpp_program(option, matrix_size, block_size=None):
    print(f"DEBUG: Starting run_cpp_program with option={option}, matrix_size={matrix_size}, block_size={block_size}")

    """
    Runs the compiled C++ matrixproduct binary with a given option, matrix size, and optional block size. Returns (execution_time, L1_dcm, L2_dcm).
    """
    # Build the command sequence for interactive input
    # We'll supply input lines to the subprocess:
    #  1) option
    #  2) matrix_size
    #  3) block_size (if needed)
    #  0) end
    input_lines = f"{option}\n{matrix_size}\n"
    if block_size is not None:
        input_lines += f"{block_size}\n"
    input_lines += "0\n"

    print(f"DEBUG: Input to be sent: {repr(input_lines)}")

    # Run make to ensure matrixproduct is built
    #print("DEBUG: Compiling matrixproduct")
    #subprocess.run(["g++", "-o", "bin/matrixproduct", "matrixproduct.cpp", "-lpapi", "-fopenmp", "-O2"], capture_output=True)
    #subprocess.run(["make", "matrixproduct"], capture_output=True)

    # Run the binary
    #command = "make matrixproduct" 
    #print("DEBUG: Compiling and Running matrixproduct")
    process = subprocess.Popen(
        #["./bin/matrixproduct"],
        ["make", "matrixproduct"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    out, err = process.communicate(input=input_lines)

    # Parse output for time and PAPI data
    # Time is shown as "Time: xxx seconds"
    # L1 DCM: <value>
    # L2 DCM: <value>
    # We'll extract them with a few simple string operations
    execution_time = ""
    l1_dcm = ""
    l2_dcm = ""

    for line in out.splitlines():
        if "Time:" in line:
            time_str = line.split(":")[-1].strip().split()[0]
            time_str = time_str.replace(',', '.')
            execution_time = time_str
        elif "L1 DCM:" in line:
            # Example: L1 DCM: 12345
            l1_dcm = line.split(":")[-1].strip()
        elif "L2 DCM:" in line:
            l2_dcm = line.split(":")[-1].strip()

    # DEBUG PRINT
    print(f"Option: {option}, Matrix Size: {matrix_size}, Block Size: {block_size}")
    print(f"Execution Time: {execution_time}, L1 DCM: {l1_dcm}, L2 DCM: {l2_dcm}")
    print(f"Output: {out}")
    if err != "":
        print(f"Error: {err}")

    return execution_time, l1_dcm, l2_dcm

def run_java_program(option, matrix_size, block_size=None):
    """
    Runs the Java version with a given option, matrix size, and optional block size. Returns (execution_time) only.
    """
    print(f"DEBUG: Starting run_java_program with option={option}, matrix_size={matrix_size}, block_size={block_size}")
    # Compile Java
    subprocess.run(["javac", "-d", "bin", "matrixproduct.java"], capture_output=True)
    
    input_lines = f"{option}\n{matrix_size}\n"
    if block_size is not None:
        input_lines += f"{block_size}\n"
    input_lines += "0\n"

    process = subprocess.Popen(
        ["java", "-cp", "bin", "matrixproduct"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        # shell=True,
    )
    out, err = process.communicate(input=input_lines)

    # Parse output for time (no cache misses for Java because we don't use PAPI there)
    execution_time = ""
    for line in out.splitlines():
        if "Time:" in line:
            time_str = line.split(":")[-1].strip().split()[0]
            time_str = time_str.replace(',', '.')
            execution_time = time_str

    # DEBUG PRINT
    print(f"Option: {option}, Matrix Size: {matrix_size}, Block Size: {block_size}")
    print(f"Execution Time: {execution_time}")
    print(f"Output: {out}")
    if err != "":
        print(f"Error: {err}")

    return execution_time

def main():
    # Remove previous data.csv if present
    if os.path.exists(f"{CSV_FILE_NAME_AND_PATH}"):
        os.remove(f"{CSV_FILE_NAME_AND_PATH}")

    # Define columns in data.csv
    fieldnames = [
        "language",
        "algorithm",
        "matrix_size",
        "block_size",
        "execution_time",
        "L1_DCM",
        "L2_DCM"
    ]

    # Create and open data.csv
    with open(f"{CSV_FILE_NAME_AND_PATH}", mode="w", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()

        # Matrix sizes
        sizes_1 = range(600, 3001, 400)  # 600 to 3000 step 400 (used in all options)
        sizes_2 = range(4096, 10241, 2048)  # 4096 to 10240 step 2048 (used for option 3)
        
        # Block sizes
        block_size_list = [128, 256, 512] # used for the block size (used for option 3)
        
        for i in range(NUMBER_TESTS_TO_RUN):
            ####################
            ### C++
            ####################
            # Options: 1,2,3,4,5
            # Option 3 is block multiplication (we handle block size separately)
            # We'll do the standard matrix sizes first
            for s in sizes_1:
                # 1) Multiplication
                print(f"Running C++ Multiplication for size {s}")
                time_, l1, l2 = run_cpp_program(option=1, matrix_size=s)
                writer.writerow({
                    "language": "C++",
                    "algorithm": "Multiplication",
                    "matrix_size": s,
                    "block_size": "",
                    "execution_time": time_,
                    "L1_DCM": l1,
                    "L2_DCM": l2
                })
                # 2) Line Multiplication
                print(f"Running C++ Line Multiplication for size {s}")
                time_, l1, l2 = run_cpp_program(option=2, matrix_size=s)
                writer.writerow({
                    "language": "C++",
                    "algorithm": "Line Multiplication",
                    "matrix_size": s,
                    "block_size": "",
                    "execution_time": time_,
                    "L1_DCM": l1,
                    "L2_DCM": l2
                })
                # 3) Block Multiplication (need block size)
                # we do it for every size in the block sizes list
                for current_block_size in block_size_list:
                    print(f"Running C++ Block Multiplication for size {s} and block size {current_block_size}")
                    time_, l1, l2 = run_cpp_program(option=3, matrix_size=s, block_size=current_block_size)
                    writer.writerow({
                        "language": "C++",
                        "algorithm": "Block Multiplication",
                        "matrix_size": s,
                        "block_size": current_block_size,
                        "execution_time": time_,
                        "L1_DCM": l1,
                        "L2_DCM": l2
                    })
                # 4) Line Multiplication MultiCore Listing 1
                print(f"Running C++ Line Multiplication MultiCore Listing 1 for size {s}")
                time_, l1, l2 = run_cpp_program(option=4, matrix_size=s)
                writer.writerow({
                    "language": "C++",
                    "algorithm": "Line Multiplication MultiCore Listing 1",
                    "matrix_size": s,
                    "block_size": "",
                    "execution_time": time_,
                    "L1_DCM": l1,
                    "L2_DCM": l2
                })
                # 5) Line Multiplication MultiCore Listing 2
                print(f"Running C++ Line Multiplication MultiCore Listing 2 for size {s}")
                time_, l1, l2 = run_cpp_program(option=5, matrix_size=s)
                writer.writerow({
                    "language": "C++",
                    "algorithm": "Line Multiplication MultiCore Listing 2",
                    "matrix_size": s,
                    "block_size": "",
                    "execution_time": time_,
                    "L1_DCM": l1,
                    "L2_DCM": l2
                })

            # Then we'll run the block multiplication again for sizes_2
            for s in sizes_2:
                # Line Multiplication (large sizes)
                print(f"Running C++ Line Multiplication (large sizes) for size {s}")
                time_, l1, l2 = run_cpp_program(option=2, matrix_size=s)
                writer.writerow({
                    "language": "C++",
                    "algorithm": "Line Multiplication (large sizes)",
                    "matrix_size": s,
                    "block_size": "",
                    "execution_time": time_,
                    "L1_DCM": l1,
                    "L2_DCM": l2
                })

                # Line Multiplication MultiCore Listing 1 (large sizes)
                print(f"Running C++ Line Multiplication MultiCore Listing 1 for size {s}")
                time_, l1, l2 = run_cpp_program(option=4, matrix_size=s)
                writer.writerow({
                    "language": "C++",
                    "algorithm": "Line Multiplication MultiCore Listing 1 (large sizes)",
                    "matrix_size": s,
                    "block_size": "",
                    "execution_time": time_,
                    "L1_DCM": l1,
                    "L2_DCM": l2
                })

                # Line Multiplication MultiCore Listing 2 (large sizes)
                print(f"Running C++ Line Multiplication MultiCore Listing 2 for size {s}")
                time_, l1, l2 = run_cpp_program(option=5, matrix_size=s)
                writer.writerow({
                    "language": "C++",
                    "algorithm": "Line Multiplication MultiCore Listing 2 (large sizes)",
                    "matrix_size": s,
                    "block_size": "",
                    "execution_time": time_,
                    "L1_DCM": l1,
                    "L2_DCM": l2
                })


                # we do it for every size in the block sizes list
                print(f"Running C++ Block Multiplication (large sizes) for size {s}")
                for current_block_size in block_size_list:
                    print(f"Running C++ Block Multiplication for size {s} and block size {current_block_size}")
                    time_, l1, l2 = run_cpp_program(option=3, matrix_size=s, block_size=current_block_size)
                    writer.writerow({
                        "language": "C++",
                        "algorithm": "Block Multiplication (large sizes)",
                        "matrix_size": s,
                        "block_size": current_block_size,
                        "execution_time": time_,
                        "L1_DCM": l1,
                        "L2_DCM": l2
                    })

            ####################
            ### Java
            ####################
            # Options: 1,2,3
            for s in sizes_1:
                # 1) Multiplication
                print(f"Running Java Multiplication for size {s}")
                time_ = run_java_program(option=1, matrix_size=s)
                writer.writerow({
                    "language": "Java",
                    "algorithm": "Multiplication",
                    "matrix_size": s,
                    "block_size": "",
                    "execution_time": time_,
                    "L1_DCM": "",
                    "L2_DCM": ""
                })
                # 2) Line Multiplication
                print(f"Running Java Line Multiplication for size {s}")
                time_ = run_java_program(option=2, matrix_size=s)
                writer.writerow({
                    "language": "Java",
                    "algorithm": "Line Multiplication",
                    "matrix_size": s,
                    "block_size": "",
                    "execution_time": time_,
                    "L1_DCM": "",
                    "L2_DCM": ""
                })
                # 3) Block Multiplication
                # we do it for every size in the block sizes list
                print(f"Running Java Block Multiplication for size {s}")
                for current_block_size in block_size_list:
                    print(f"Running Java Block Multiplication for size {s} and block size {current_block_size}")
                    time_ = run_java_program(option=3, matrix_size=s, block_size=current_block_size)
                    writer.writerow({
                        "language": "Java",
                        "algorithm": "Block Multiplication",
                        "matrix_size": s,
                        "block_size": current_block_size,
                        "execution_time": time_,
                        "L1_DCM": "",
                        "L2_DCM": ""
                    })

            # Then we'll run the block multiplication again for sizes_2
            for s in sizes_2:
                # we do it for every size in the block sizes list
                print(f"Running Java Block Multiplication (large sizes) for size {s}")
                for current_block_size in block_size_list:
                    print(f"Running Java Block Multiplication for size {s} and block size {current_block_size}")
                    time_ = run_java_program(option=3, matrix_size=s, block_size=current_block_size)
                    writer.writerow({
                        "language": "Java",
                        "algorithm": "Block Multiplication (large sizes)",
                        "matrix_size": s,
                        "block_size": current_block_size,
                        "execution_time": time_,
                        "L1_DCM": "",
                        "L2_DCM": ""
                    })
    
    for attempt in range(MAX_RETRIES):
        try:
            with open(CSV_FILE_NAME_AND_PATH, "rb") as file:
                data = {"content": f"{CSV_FILE_NAME_AND_PATH}file"}
                files = {"file": file}
                response = requests.post(DISCORD_WEBHOOK_URL, data=data, files=files)

            if response.status_code == 200 or response.status_code == 204:
                print("File sent successfully!")
                break  # Exit loop if successful
            else:
                print(f"Failed to send file, status code: {response.status_code}, response: {response.text}")

        except Exception as e:
            print(f"Error: {e}")

        if attempt < MAX_RETRIES - 1:
            print(f"Retrying in {RETRY_DELAY} seconds...")
            time.sleep(RETRY_DELAY)
        else:
            print("Max retries reached. Failed to send file.")

if __name__ == "__main__":
    main()