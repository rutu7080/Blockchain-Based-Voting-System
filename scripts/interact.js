const { ethers } = require("hardhat");

async function main() {
    const [deployer] = await ethers.getSigners();

    const contractAddress = "0x5FbDB2315678afecb367f032d93F642f64180aa3";
    const Voting = await ethers.getContractFactory("Voting");
    const voting = await Voting.attach(contractAddress);

    // Example: add candidate
    const tx = await voting.addCandidate("Alice");
    await tx.wait();

    console.log("Candidate added!");
}

main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
});
